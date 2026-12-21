grammar MedScript;

// Parser rules (20 rules total; 14 statement rules)
script          : experiment EOF ;
experiment      : 'experiment' IDENT '{' statement* '}' ;

statement       : modelRule
                | useRule
                | skipRule
                | deviceRule
                | weightsRule
                | benchmarkRule
                | categoriesRule
                | expectRule
                | askRule
                | retriesRule
                | timeoutRule
                | reportRule
                | logPrefixRule
                | whenRule
                ;

modelRule       : 'model' STRING ('temperature' numberVal)? ';' ;
useRule         : 'use' TOOL ('quantize' QUANT_LEVEL)? ';' ;
skipRule        : 'skip' TOOL ';' ;
deviceRule      : 'device' DEVICE ';' ;
weightsRule     : 'weights' STRING ';' ;
benchmarkRule   : 'benchmark' IDENT 'cases' INT ';' ;
categoriesRule  : 'categories' IDENT (',' IDENT)* ';' ;
expectRule      : 'expect' IDENT COMP_OP numberVal ';' ;
askRule         : 'ask' STRING 'on' STRING ';' ;
retriesRule     : 'retries' INT ';' ;
timeoutRule     : 'timeout' INT ';' ;
reportRule      : 'report' STRING ';' ;
logPrefixRule   : 'log_prefix' IDENT ';' ;
whenRule        : 'when' condition ('and' condition)* 'then' action ';' ;
condition       : RESOURCE COMP_OP numberVal ;
numberVal       : NUMBER | INT ;
action          : 'skip' TOOL | 'quantize' TOOL QUANT_LEVEL ;

// Lexer rules
TOOL            : 'classifier' | 'segmentation' | 'vqa' | 'llava_med'
                | 'grounding' | 'report_gen' | 'synthesis'
                | 'visualizer' | 'dicom' ;
QUANT_LEVEL     : '4bit' | '8bit' | '16bit' ;
DEVICE          : 'cpu' | 'cuda' | 'mps' ;
RESOURCE        : 'vram' | 'ram' ;
COMP_OP         : '<=' | '>=' | '<' | '>' | '==' ;
INT             : [0-9]+ ;
NUMBER          : '-'? [0-9]+ ('.' [0-9]+)? ;
STRING          : '"' (~["\r\n])* '"' ;
IDENT           : [a-zA-Z_][a-zA-Z0-9_]* ;
LINE_COMMENT    : '//' ~[\r\n]* -> skip ;
WS              : [ \t\r\n]+ -> skip ;
