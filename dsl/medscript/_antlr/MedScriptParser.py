# Generated from grammar/MedScript.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,36,170,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,2,13,7,13,
        2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,1,0,
        1,0,1,0,1,1,1,1,1,1,1,1,5,1,48,8,1,10,1,12,1,51,9,1,1,1,1,1,1,2,
        1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,3,2,69,8,2,1,
        3,1,3,1,3,1,3,3,3,75,8,3,1,3,1,3,1,4,1,4,1,4,1,4,3,4,83,8,4,1,4,
        1,4,1,5,1,5,1,5,1,5,1,6,1,6,1,6,1,6,1,7,1,7,1,7,1,7,1,8,1,8,1,8,
        1,8,1,8,1,8,1,9,1,9,1,9,1,9,5,9,109,8,9,10,9,12,9,112,9,9,1,9,1,
        9,1,10,1,10,1,10,1,10,1,10,1,10,1,11,1,11,1,11,1,11,1,11,1,11,1,
        12,1,12,1,12,1,12,1,13,1,13,1,13,1,13,1,14,1,14,1,14,1,14,1,15,1,
        15,1,15,1,15,1,16,1,16,1,16,1,16,5,16,148,8,16,10,16,12,16,151,9,
        16,1,16,1,16,1,16,1,16,1,17,1,17,1,17,1,17,1,18,1,18,1,19,1,19,1,
        19,1,19,1,19,3,19,168,8,19,1,19,0,0,20,0,2,4,6,8,10,12,14,16,18,
        20,22,24,26,28,30,32,34,36,38,0,1,1,0,31,32,168,0,40,1,0,0,0,2,43,
        1,0,0,0,4,68,1,0,0,0,6,70,1,0,0,0,8,78,1,0,0,0,10,86,1,0,0,0,12,
        90,1,0,0,0,14,94,1,0,0,0,16,98,1,0,0,0,18,104,1,0,0,0,20,115,1,0,
        0,0,22,121,1,0,0,0,24,127,1,0,0,0,26,131,1,0,0,0,28,135,1,0,0,0,
        30,139,1,0,0,0,32,143,1,0,0,0,34,156,1,0,0,0,36,160,1,0,0,0,38,167,
        1,0,0,0,40,41,3,2,1,0,41,42,5,0,0,1,42,1,1,0,0,0,43,44,5,1,0,0,44,
        45,5,34,0,0,45,49,5,2,0,0,46,48,3,4,2,0,47,46,1,0,0,0,48,51,1,0,
        0,0,49,47,1,0,0,0,49,50,1,0,0,0,50,52,1,0,0,0,51,49,1,0,0,0,52,53,
        5,3,0,0,53,3,1,0,0,0,54,69,3,6,3,0,55,69,3,8,4,0,56,69,3,10,5,0,
        57,69,3,12,6,0,58,69,3,14,7,0,59,69,3,16,8,0,60,69,3,18,9,0,61,69,
        3,20,10,0,62,69,3,22,11,0,63,69,3,24,12,0,64,69,3,26,13,0,65,69,
        3,28,14,0,66,69,3,30,15,0,67,69,3,32,16,0,68,54,1,0,0,0,68,55,1,
        0,0,0,68,56,1,0,0,0,68,57,1,0,0,0,68,58,1,0,0,0,68,59,1,0,0,0,68,
        60,1,0,0,0,68,61,1,0,0,0,68,62,1,0,0,0,68,63,1,0,0,0,68,64,1,0,0,
        0,68,65,1,0,0,0,68,66,1,0,0,0,68,67,1,0,0,0,69,5,1,0,0,0,70,71,5,
        4,0,0,71,74,5,33,0,0,72,73,5,5,0,0,73,75,3,36,18,0,74,72,1,0,0,0,
        74,75,1,0,0,0,75,76,1,0,0,0,76,77,5,6,0,0,77,7,1,0,0,0,78,79,5,7,
        0,0,79,82,5,26,0,0,80,81,5,8,0,0,81,83,5,27,0,0,82,80,1,0,0,0,82,
        83,1,0,0,0,83,84,1,0,0,0,84,85,5,6,0,0,85,9,1,0,0,0,86,87,5,9,0,
        0,87,88,5,26,0,0,88,89,5,6,0,0,89,11,1,0,0,0,90,91,5,10,0,0,91,92,
        5,28,0,0,92,93,5,6,0,0,93,13,1,0,0,0,94,95,5,11,0,0,95,96,5,33,0,
        0,96,97,5,6,0,0,97,15,1,0,0,0,98,99,5,12,0,0,99,100,5,34,0,0,100,
        101,5,13,0,0,101,102,5,31,0,0,102,103,5,6,0,0,103,17,1,0,0,0,104,
        105,5,14,0,0,105,110,5,34,0,0,106,107,5,15,0,0,107,109,5,34,0,0,
        108,106,1,0,0,0,109,112,1,0,0,0,110,108,1,0,0,0,110,111,1,0,0,0,
        111,113,1,0,0,0,112,110,1,0,0,0,113,114,5,6,0,0,114,19,1,0,0,0,115,
        116,5,16,0,0,116,117,5,34,0,0,117,118,5,30,0,0,118,119,3,36,18,0,
        119,120,5,6,0,0,120,21,1,0,0,0,121,122,5,17,0,0,122,123,5,33,0,0,
        123,124,5,18,0,0,124,125,5,33,0,0,125,126,5,6,0,0,126,23,1,0,0,0,
        127,128,5,19,0,0,128,129,5,31,0,0,129,130,5,6,0,0,130,25,1,0,0,0,
        131,132,5,20,0,0,132,133,5,31,0,0,133,134,5,6,0,0,134,27,1,0,0,0,
        135,136,5,21,0,0,136,137,5,33,0,0,137,138,5,6,0,0,138,29,1,0,0,0,
        139,140,5,22,0,0,140,141,5,34,0,0,141,142,5,6,0,0,142,31,1,0,0,0,
        143,144,5,23,0,0,144,149,3,34,17,0,145,146,5,24,0,0,146,148,3,34,
        17,0,147,145,1,0,0,0,148,151,1,0,0,0,149,147,1,0,0,0,149,150,1,0,
        0,0,150,152,1,0,0,0,151,149,1,0,0,0,152,153,5,25,0,0,153,154,3,38,
        19,0,154,155,5,6,0,0,155,33,1,0,0,0,156,157,5,29,0,0,157,158,5,30,
        0,0,158,159,3,36,18,0,159,35,1,0,0,0,160,161,7,0,0,0,161,37,1,0,
        0,0,162,163,5,9,0,0,163,168,5,26,0,0,164,165,5,8,0,0,165,166,5,26,
        0,0,166,168,5,27,0,0,167,162,1,0,0,0,167,164,1,0,0,0,168,39,1,0,
        0,0,7,49,68,74,82,110,149,167
    ]

class MedScriptParser ( Parser ):

    grammarFileName = "MedScript.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'experiment'", "'{'", "'}'", "'model'", 
                     "'temperature'", "';'", "'use'", "'quantize'", "'skip'", 
                     "'device'", "'weights'", "'benchmark'", "'cases'", 
                     "'categories'", "','", "'expect'", "'ask'", "'on'", 
                     "'retries'", "'timeout'", "'report'", "'log_prefix'", 
                     "'when'", "'and'", "'then'" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "TOOL", "QUANT_LEVEL", "DEVICE", 
                      "RESOURCE", "COMP_OP", "INT", "NUMBER", "STRING", 
                      "IDENT", "LINE_COMMENT", "WS" ]

    RULE_script = 0
    RULE_experiment = 1
    RULE_statement = 2
    RULE_modelRule = 3
    RULE_useRule = 4
    RULE_skipRule = 5
    RULE_deviceRule = 6
    RULE_weightsRule = 7
    RULE_benchmarkRule = 8
    RULE_categoriesRule = 9
    RULE_expectRule = 10
    RULE_askRule = 11
    RULE_retriesRule = 12
    RULE_timeoutRule = 13
    RULE_reportRule = 14
    RULE_logPrefixRule = 15
    RULE_whenRule = 16
    RULE_condition = 17
    RULE_numberVal = 18
    RULE_action = 19

    ruleNames =  [ "script", "experiment", "statement", "modelRule", "useRule", 
                   "skipRule", "deviceRule", "weightsRule", "benchmarkRule", 
                   "categoriesRule", "expectRule", "askRule", "retriesRule", 
                   "timeoutRule", "reportRule", "logPrefixRule", "whenRule", 
                   "condition", "numberVal", "action" ]

    EOF = Token.EOF
    T__0=1
    T__1=2
    T__2=3
    T__3=4
    T__4=5
    T__5=6
    T__6=7
    T__7=8
    T__8=9
    T__9=10
    T__10=11
    T__11=12
    T__12=13
    T__13=14
    T__14=15
    T__15=16
    T__16=17
    T__17=18
    T__18=19
    T__19=20
    T__20=21
    T__21=22
    T__22=23
    T__23=24
    T__24=25
    TOOL=26
    QUANT_LEVEL=27
    DEVICE=28
    RESOURCE=29
    COMP_OP=30
    INT=31
    NUMBER=32
    STRING=33
    IDENT=34
    LINE_COMMENT=35
    WS=36

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ScriptContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def experiment(self):
            return self.getTypedRuleContext(MedScriptParser.ExperimentContext,0)


        def EOF(self):
            return self.getToken(MedScriptParser.EOF, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_script

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitScript" ):
                return visitor.visitScript(self)
            else:
                return visitor.visitChildren(self)




    def script(self):

        localctx = MedScriptParser.ScriptContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_script)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 40
            self.experiment()
            self.state = 41
            self.match(MedScriptParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExperimentContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(MedScriptParser.IDENT, 0)

        def statement(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(MedScriptParser.StatementContext)
            else:
                return self.getTypedRuleContext(MedScriptParser.StatementContext,i)


        def getRuleIndex(self):
            return MedScriptParser.RULE_experiment

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitExperiment" ):
                return visitor.visitExperiment(self)
            else:
                return visitor.visitChildren(self)




    def experiment(self):

        localctx = MedScriptParser.ExperimentContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_experiment)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 43
            self.match(MedScriptParser.T__0)
            self.state = 44
            self.match(MedScriptParser.IDENT)
            self.state = 45
            self.match(MedScriptParser.T__1)
            self.state = 49
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 16473744) != 0):
                self.state = 46
                self.statement()
                self.state = 51
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 52
            self.match(MedScriptParser.T__2)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StatementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def modelRule(self):
            return self.getTypedRuleContext(MedScriptParser.ModelRuleContext,0)


        def useRule(self):
            return self.getTypedRuleContext(MedScriptParser.UseRuleContext,0)


        def skipRule(self):
            return self.getTypedRuleContext(MedScriptParser.SkipRuleContext,0)


        def deviceRule(self):
            return self.getTypedRuleContext(MedScriptParser.DeviceRuleContext,0)


        def weightsRule(self):
            return self.getTypedRuleContext(MedScriptParser.WeightsRuleContext,0)


        def benchmarkRule(self):
            return self.getTypedRuleContext(MedScriptParser.BenchmarkRuleContext,0)


        def categoriesRule(self):
            return self.getTypedRuleContext(MedScriptParser.CategoriesRuleContext,0)


        def expectRule(self):
            return self.getTypedRuleContext(MedScriptParser.ExpectRuleContext,0)


        def askRule(self):
            return self.getTypedRuleContext(MedScriptParser.AskRuleContext,0)


        def retriesRule(self):
            return self.getTypedRuleContext(MedScriptParser.RetriesRuleContext,0)


        def timeoutRule(self):
            return self.getTypedRuleContext(MedScriptParser.TimeoutRuleContext,0)


        def reportRule(self):
            return self.getTypedRuleContext(MedScriptParser.ReportRuleContext,0)


        def logPrefixRule(self):
            return self.getTypedRuleContext(MedScriptParser.LogPrefixRuleContext,0)


        def whenRule(self):
            return self.getTypedRuleContext(MedScriptParser.WhenRuleContext,0)


        def getRuleIndex(self):
            return MedScriptParser.RULE_statement

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitStatement" ):
                return visitor.visitStatement(self)
            else:
                return visitor.visitChildren(self)




    def statement(self):

        localctx = MedScriptParser.StatementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_statement)
        try:
            self.state = 68
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [4]:
                self.enterOuterAlt(localctx, 1)
                self.state = 54
                self.modelRule()
                pass
            elif token in [7]:
                self.enterOuterAlt(localctx, 2)
                self.state = 55
                self.useRule()
                pass
            elif token in [9]:
                self.enterOuterAlt(localctx, 3)
                self.state = 56
                self.skipRule()
                pass
            elif token in [10]:
                self.enterOuterAlt(localctx, 4)
                self.state = 57
                self.deviceRule()
                pass
            elif token in [11]:
                self.enterOuterAlt(localctx, 5)
                self.state = 58
                self.weightsRule()
                pass
            elif token in [12]:
                self.enterOuterAlt(localctx, 6)
                self.state = 59
                self.benchmarkRule()
                pass
            elif token in [14]:
                self.enterOuterAlt(localctx, 7)
                self.state = 60
                self.categoriesRule()
                pass
            elif token in [16]:
                self.enterOuterAlt(localctx, 8)
                self.state = 61
                self.expectRule()
                pass
            elif token in [17]:
                self.enterOuterAlt(localctx, 9)
                self.state = 62
                self.askRule()
                pass
            elif token in [19]:
                self.enterOuterAlt(localctx, 10)
                self.state = 63
                self.retriesRule()
                pass
            elif token in [20]:
                self.enterOuterAlt(localctx, 11)
                self.state = 64
                self.timeoutRule()
                pass
            elif token in [21]:
                self.enterOuterAlt(localctx, 12)
                self.state = 65
                self.reportRule()
                pass
            elif token in [22]:
                self.enterOuterAlt(localctx, 13)
                self.state = 66
                self.logPrefixRule()
                pass
            elif token in [23]:
                self.enterOuterAlt(localctx, 14)
                self.state = 67
                self.whenRule()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ModelRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def STRING(self):
            return self.getToken(MedScriptParser.STRING, 0)

        def numberVal(self):
            return self.getTypedRuleContext(MedScriptParser.NumberValContext,0)


        def getRuleIndex(self):
            return MedScriptParser.RULE_modelRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitModelRule" ):
                return visitor.visitModelRule(self)
            else:
                return visitor.visitChildren(self)




    def modelRule(self):

        localctx = MedScriptParser.ModelRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_modelRule)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 70
            self.match(MedScriptParser.T__3)
            self.state = 71
            self.match(MedScriptParser.STRING)
            self.state = 74
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==5:
                self.state = 72
                self.match(MedScriptParser.T__4)
                self.state = 73
                self.numberVal()


            self.state = 76
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class UseRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def TOOL(self):
            return self.getToken(MedScriptParser.TOOL, 0)

        def QUANT_LEVEL(self):
            return self.getToken(MedScriptParser.QUANT_LEVEL, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_useRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitUseRule" ):
                return visitor.visitUseRule(self)
            else:
                return visitor.visitChildren(self)




    def useRule(self):

        localctx = MedScriptParser.UseRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_useRule)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 78
            self.match(MedScriptParser.T__6)
            self.state = 79
            self.match(MedScriptParser.TOOL)
            self.state = 82
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==8:
                self.state = 80
                self.match(MedScriptParser.T__7)
                self.state = 81
                self.match(MedScriptParser.QUANT_LEVEL)


            self.state = 84
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class SkipRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def TOOL(self):
            return self.getToken(MedScriptParser.TOOL, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_skipRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitSkipRule" ):
                return visitor.visitSkipRule(self)
            else:
                return visitor.visitChildren(self)




    def skipRule(self):

        localctx = MedScriptParser.SkipRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_skipRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 86
            self.match(MedScriptParser.T__8)
            self.state = 87
            self.match(MedScriptParser.TOOL)
            self.state = 88
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class DeviceRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def DEVICE(self):
            return self.getToken(MedScriptParser.DEVICE, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_deviceRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDeviceRule" ):
                return visitor.visitDeviceRule(self)
            else:
                return visitor.visitChildren(self)




    def deviceRule(self):

        localctx = MedScriptParser.DeviceRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_deviceRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 90
            self.match(MedScriptParser.T__9)
            self.state = 91
            self.match(MedScriptParser.DEVICE)
            self.state = 92
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class WeightsRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def STRING(self):
            return self.getToken(MedScriptParser.STRING, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_weightsRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitWeightsRule" ):
                return visitor.visitWeightsRule(self)
            else:
                return visitor.visitChildren(self)




    def weightsRule(self):

        localctx = MedScriptParser.WeightsRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 14, self.RULE_weightsRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 94
            self.match(MedScriptParser.T__10)
            self.state = 95
            self.match(MedScriptParser.STRING)
            self.state = 96
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class BenchmarkRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(MedScriptParser.IDENT, 0)

        def INT(self):
            return self.getToken(MedScriptParser.INT, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_benchmarkRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitBenchmarkRule" ):
                return visitor.visitBenchmarkRule(self)
            else:
                return visitor.visitChildren(self)




    def benchmarkRule(self):

        localctx = MedScriptParser.BenchmarkRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 16, self.RULE_benchmarkRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 98
            self.match(MedScriptParser.T__11)
            self.state = 99
            self.match(MedScriptParser.IDENT)
            self.state = 100
            self.match(MedScriptParser.T__12)
            self.state = 101
            self.match(MedScriptParser.INT)
            self.state = 102
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class CategoriesRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self, i:int=None):
            if i is None:
                return self.getTokens(MedScriptParser.IDENT)
            else:
                return self.getToken(MedScriptParser.IDENT, i)

        def getRuleIndex(self):
            return MedScriptParser.RULE_categoriesRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitCategoriesRule" ):
                return visitor.visitCategoriesRule(self)
            else:
                return visitor.visitChildren(self)




    def categoriesRule(self):

        localctx = MedScriptParser.CategoriesRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 18, self.RULE_categoriesRule)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 104
            self.match(MedScriptParser.T__13)
            self.state = 105
            self.match(MedScriptParser.IDENT)
            self.state = 110
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==15:
                self.state = 106
                self.match(MedScriptParser.T__14)
                self.state = 107
                self.match(MedScriptParser.IDENT)
                self.state = 112
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 113
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExpectRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(MedScriptParser.IDENT, 0)

        def COMP_OP(self):
            return self.getToken(MedScriptParser.COMP_OP, 0)

        def numberVal(self):
            return self.getTypedRuleContext(MedScriptParser.NumberValContext,0)


        def getRuleIndex(self):
            return MedScriptParser.RULE_expectRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitExpectRule" ):
                return visitor.visitExpectRule(self)
            else:
                return visitor.visitChildren(self)




    def expectRule(self):

        localctx = MedScriptParser.ExpectRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 20, self.RULE_expectRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 115
            self.match(MedScriptParser.T__15)
            self.state = 116
            self.match(MedScriptParser.IDENT)
            self.state = 117
            self.match(MedScriptParser.COMP_OP)
            self.state = 118
            self.numberVal()
            self.state = 119
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class AskRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def STRING(self, i:int=None):
            if i is None:
                return self.getTokens(MedScriptParser.STRING)
            else:
                return self.getToken(MedScriptParser.STRING, i)

        def getRuleIndex(self):
            return MedScriptParser.RULE_askRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAskRule" ):
                return visitor.visitAskRule(self)
            else:
                return visitor.visitChildren(self)




    def askRule(self):

        localctx = MedScriptParser.AskRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_askRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 121
            self.match(MedScriptParser.T__16)
            self.state = 122
            self.match(MedScriptParser.STRING)
            self.state = 123
            self.match(MedScriptParser.T__17)
            self.state = 124
            self.match(MedScriptParser.STRING)
            self.state = 125
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class RetriesRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def INT(self):
            return self.getToken(MedScriptParser.INT, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_retriesRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRetriesRule" ):
                return visitor.visitRetriesRule(self)
            else:
                return visitor.visitChildren(self)




    def retriesRule(self):

        localctx = MedScriptParser.RetriesRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 24, self.RULE_retriesRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 127
            self.match(MedScriptParser.T__18)
            self.state = 128
            self.match(MedScriptParser.INT)
            self.state = 129
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TimeoutRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def INT(self):
            return self.getToken(MedScriptParser.INT, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_timeoutRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTimeoutRule" ):
                return visitor.visitTimeoutRule(self)
            else:
                return visitor.visitChildren(self)




    def timeoutRule(self):

        localctx = MedScriptParser.TimeoutRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 26, self.RULE_timeoutRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 131
            self.match(MedScriptParser.T__19)
            self.state = 132
            self.match(MedScriptParser.INT)
            self.state = 133
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ReportRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def STRING(self):
            return self.getToken(MedScriptParser.STRING, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_reportRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitReportRule" ):
                return visitor.visitReportRule(self)
            else:
                return visitor.visitChildren(self)




    def reportRule(self):

        localctx = MedScriptParser.ReportRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 28, self.RULE_reportRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 135
            self.match(MedScriptParser.T__20)
            self.state = 136
            self.match(MedScriptParser.STRING)
            self.state = 137
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class LogPrefixRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(MedScriptParser.IDENT, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_logPrefixRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitLogPrefixRule" ):
                return visitor.visitLogPrefixRule(self)
            else:
                return visitor.visitChildren(self)




    def logPrefixRule(self):

        localctx = MedScriptParser.LogPrefixRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 30, self.RULE_logPrefixRule)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 139
            self.match(MedScriptParser.T__21)
            self.state = 140
            self.match(MedScriptParser.IDENT)
            self.state = 141
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class WhenRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def condition(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(MedScriptParser.ConditionContext)
            else:
                return self.getTypedRuleContext(MedScriptParser.ConditionContext,i)


        def action(self):
            return self.getTypedRuleContext(MedScriptParser.ActionContext,0)


        def getRuleIndex(self):
            return MedScriptParser.RULE_whenRule

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitWhenRule" ):
                return visitor.visitWhenRule(self)
            else:
                return visitor.visitChildren(self)




    def whenRule(self):

        localctx = MedScriptParser.WhenRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 32, self.RULE_whenRule)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 143
            self.match(MedScriptParser.T__22)
            self.state = 144
            self.condition()
            self.state = 149
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==24:
                self.state = 145
                self.match(MedScriptParser.T__23)
                self.state = 146
                self.condition()
                self.state = 151
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 152
            self.match(MedScriptParser.T__24)
            self.state = 153
            self.action()
            self.state = 154
            self.match(MedScriptParser.T__5)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ConditionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def RESOURCE(self):
            return self.getToken(MedScriptParser.RESOURCE, 0)

        def COMP_OP(self):
            return self.getToken(MedScriptParser.COMP_OP, 0)

        def numberVal(self):
            return self.getTypedRuleContext(MedScriptParser.NumberValContext,0)


        def getRuleIndex(self):
            return MedScriptParser.RULE_condition

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitCondition" ):
                return visitor.visitCondition(self)
            else:
                return visitor.visitChildren(self)




    def condition(self):

        localctx = MedScriptParser.ConditionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 34, self.RULE_condition)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 156
            self.match(MedScriptParser.RESOURCE)
            self.state = 157
            self.match(MedScriptParser.COMP_OP)
            self.state = 158
            self.numberVal()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class NumberValContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NUMBER(self):
            return self.getToken(MedScriptParser.NUMBER, 0)

        def INT(self):
            return self.getToken(MedScriptParser.INT, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_numberVal

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNumberVal" ):
                return visitor.visitNumberVal(self)
            else:
                return visitor.visitChildren(self)




    def numberVal(self):

        localctx = MedScriptParser.NumberValContext(self, self._ctx, self.state)
        self.enterRule(localctx, 36, self.RULE_numberVal)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 160
            _la = self._input.LA(1)
            if not(_la==31 or _la==32):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ActionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def TOOL(self):
            return self.getToken(MedScriptParser.TOOL, 0)

        def QUANT_LEVEL(self):
            return self.getToken(MedScriptParser.QUANT_LEVEL, 0)

        def getRuleIndex(self):
            return MedScriptParser.RULE_action

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAction" ):
                return visitor.visitAction(self)
            else:
                return visitor.visitChildren(self)




    def action(self):

        localctx = MedScriptParser.ActionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 38, self.RULE_action)
        try:
            self.state = 167
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [9]:
                self.enterOuterAlt(localctx, 1)
                self.state = 162
                self.match(MedScriptParser.T__8)
                self.state = 163
                self.match(MedScriptParser.TOOL)
                pass
            elif token in [8]:
                self.enterOuterAlt(localctx, 2)
                self.state = 164
                self.match(MedScriptParser.T__7)
                self.state = 165
                self.match(MedScriptParser.TOOL)
                self.state = 166
                self.match(MedScriptParser.QUANT_LEVEL)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





