"""ANTLR4-generated parser and AST-building visitor for MedScript."""
from __future__ import annotations
from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from . import ast as A
from .errors import MedScriptSyntaxError
from ._antlr.MedScriptLexer import MedScriptLexer
from ._antlr.MedScriptParser import MedScriptParser
from ._antlr.MedScriptVisitor import MedScriptVisitor


class _StrictErrorListener(ErrorListener):
    """Raise MedScriptSyntaxError with exact line and column on any lex/parse error."""

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):  # noqa: N802
        raise MedScriptSyntaxError(msg, line=int(line), column=int(column) + 1)


def _unquote(tok_text: str) -> str:
    return tok_text[1:-1]


class _ASTBuilder(MedScriptVisitor):
    """ANTLR4 parse-tree visitor that constructs immutable MedScript AST nodes."""

    def visitScript(self, ctx: MedScriptParser.ScriptContext) -> A.Experiment:
        return self.visit(ctx.experiment())

    def visitExperiment(self, ctx: MedScriptParser.ExperimentContext) -> A.Experiment:
        name = ctx.IDENT().getText()
        stmts = tuple(self.visit(s) for s in ctx.statement())
        return A.Experiment(name=name, statements=stmts)

    def visitStatement(self, ctx: MedScriptParser.StatementContext) -> A.Statement:
        return self.visit(ctx.getChild(0))

    def visitModelRule(self, ctx: MedScriptParser.ModelRuleContext) -> A.ModelRule:
        line = ctx.start.line
        name = _unquote(ctx.STRING().getText())
        nv = ctx.numberVal()
        temp = float(nv.getText()) if nv is not None else None
        return A.ModelRule(line=line, name=name, temperature=temp)

    def visitUseRule(self, ctx: MedScriptParser.UseRuleContext) -> A.UseRule:
        line = ctx.start.line
        tool = ctx.TOOL().getText()
        q = ctx.QUANT_LEVEL().getText() if ctx.QUANT_LEVEL() is not None else None
        return A.UseRule(line=line, tool=tool, quantize=q)

    def visitSkipRule(self, ctx: MedScriptParser.SkipRuleContext) -> A.SkipRule:
        return A.SkipRule(line=ctx.start.line, tool=ctx.TOOL().getText())

    def visitDeviceRule(self, ctx: MedScriptParser.DeviceRuleContext) -> A.DeviceRule:
        return A.DeviceRule(line=ctx.start.line, device=ctx.DEVICE().getText())

    def visitWeightsRule(self, ctx: MedScriptParser.WeightsRuleContext) -> A.WeightsRule:
        return A.WeightsRule(line=ctx.start.line, path=_unquote(ctx.STRING().getText()))

    def visitBenchmarkRule(self, ctx: MedScriptParser.BenchmarkRuleContext) -> A.BenchmarkRule:
        return A.BenchmarkRule(
            line=ctx.start.line,
            dataset=ctx.IDENT().getText(),
            cases=int(ctx.INT().getText()),
        )

    def visitCategoriesRule(self, ctx: MedScriptParser.CategoriesRuleContext) -> A.CategoriesRule:
        cats = tuple(t.getText() for t in ctx.IDENT())
        return A.CategoriesRule(line=ctx.start.line, categories=cats)

    def visitExpectRule(self, ctx: MedScriptParser.ExpectRuleContext) -> A.ExpectRule:
        return A.ExpectRule(
            line=ctx.start.line,
            metric=ctx.IDENT().getText(),
            op=ctx.COMP_OP().getText(),
            threshold=float(ctx.numberVal().getText()),
        )

    def visitAskRule(self, ctx: MedScriptParser.AskRuleContext) -> A.AskRule:
        return A.AskRule(
            line=ctx.start.line,
            prompt=_unquote(ctx.STRING(0).getText()),
            image_path=_unquote(ctx.STRING(1).getText()),
        )

    def visitRetriesRule(self, ctx: MedScriptParser.RetriesRuleContext) -> A.RetriesRule:
        return A.RetriesRule(line=ctx.start.line, count=int(ctx.INT().getText()))

    def visitTimeoutRule(self, ctx: MedScriptParser.TimeoutRuleContext) -> A.TimeoutRule:
        return A.TimeoutRule(line=ctx.start.line, seconds=int(ctx.INT().getText()))

    def visitReportRule(self, ctx: MedScriptParser.ReportRuleContext) -> A.ReportRule:
        return A.ReportRule(line=ctx.start.line, path=_unquote(ctx.STRING().getText()))

    def visitLogPrefixRule(self, ctx: MedScriptParser.LogPrefixRuleContext) -> A.LogPrefixRule:
        return A.LogPrefixRule(line=ctx.start.line, prefix=ctx.IDENT().getText())

    def visitWhenRule(self, ctx: MedScriptParser.WhenRuleContext) -> A.WhenRule:
        conds = tuple(self.visit(c) for c in ctx.condition())
        action = self.visit(ctx.action())
        return A.WhenRule(line=ctx.start.line, conditions=conds, action=action)

    def visitCondition(self, ctx: MedScriptParser.ConditionContext) -> A.Comparison:
        return A.Comparison(
            field=ctx.RESOURCE().getText(),
            op=ctx.COMP_OP().getText(),
            value=float(ctx.numberVal().getText()),
        )

    def visitAction(self, ctx: MedScriptParser.ActionContext) -> A.Action:
        tool = ctx.TOOL().getText()
        if ctx.QUANT_LEVEL() is not None:
            return A.QuantizeAction(tool=tool, level=ctx.QUANT_LEVEL().getText())
        return A.SkipAction(tool=tool)


def _parse_raw(text: str):
    listener = _StrictErrorListener()
    lexer = MedScriptLexer(InputStream(text))
    lexer.removeErrorListeners()
    lexer.addErrorListener(listener)

    stream = CommonTokenStream(lexer)
    parser = MedScriptParser(stream)
    parser.removeErrorListeners()
    parser.addErrorListener(listener)

    tree = parser.script()
    return parser, tree


def parse(text: str) -> A.Experiment:
    """Parse MedScript source using the ANTLR4-generated parser and AST visitor.

    Requires: ``text`` is a str of MedScript source.
    Ensures: returns an immutable ``Experiment`` AST whose statements keep source order.
    Raises: MedScriptSyntaxError (never a raw ANTLR exception) for any lexical or syntax error.
    """
    _, tree = _parse_raw(text)
    return _ASTBuilder().visit(tree)


def parse_tree_str(text: str) -> str:
    """Return the ANTLR4 concrete parse tree in S-expression form.

    Requires: ``text`` is MedScript source. Ensures: a non-empty string.
    Raises: MedScriptSyntaxError on syntax errors.
    """
    parser, tree = _parse_raw(text)
    return tree.toStringTree(recog=parser)
