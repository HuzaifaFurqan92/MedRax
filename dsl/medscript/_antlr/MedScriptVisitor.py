# Generated from grammar/MedScript.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .MedScriptParser import MedScriptParser
else:
    from MedScriptParser import MedScriptParser

# This class defines a complete generic visitor for a parse tree produced by MedScriptParser.

class MedScriptVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by MedScriptParser#script.
    def visitScript(self, ctx:MedScriptParser.ScriptContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#experiment.
    def visitExperiment(self, ctx:MedScriptParser.ExperimentContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#statement.
    def visitStatement(self, ctx:MedScriptParser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#modelRule.
    def visitModelRule(self, ctx:MedScriptParser.ModelRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#useRule.
    def visitUseRule(self, ctx:MedScriptParser.UseRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#skipRule.
    def visitSkipRule(self, ctx:MedScriptParser.SkipRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#deviceRule.
    def visitDeviceRule(self, ctx:MedScriptParser.DeviceRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#weightsRule.
    def visitWeightsRule(self, ctx:MedScriptParser.WeightsRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#benchmarkRule.
    def visitBenchmarkRule(self, ctx:MedScriptParser.BenchmarkRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#categoriesRule.
    def visitCategoriesRule(self, ctx:MedScriptParser.CategoriesRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#expectRule.
    def visitExpectRule(self, ctx:MedScriptParser.ExpectRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#askRule.
    def visitAskRule(self, ctx:MedScriptParser.AskRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#retriesRule.
    def visitRetriesRule(self, ctx:MedScriptParser.RetriesRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#timeoutRule.
    def visitTimeoutRule(self, ctx:MedScriptParser.TimeoutRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#reportRule.
    def visitReportRule(self, ctx:MedScriptParser.ReportRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#logPrefixRule.
    def visitLogPrefixRule(self, ctx:MedScriptParser.LogPrefixRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#whenRule.
    def visitWhenRule(self, ctx:MedScriptParser.WhenRuleContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#condition.
    def visitCondition(self, ctx:MedScriptParser.ConditionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#numberVal.
    def visitNumberVal(self, ctx:MedScriptParser.NumberValContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by MedScriptParser#action.
    def visitAction(self, ctx:MedScriptParser.ActionContext):
        return self.visitChildren(ctx)



del MedScriptParser