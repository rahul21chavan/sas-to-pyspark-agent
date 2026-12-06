data employees;
  input name $ dept $ salary;
  datalines;
alice sales 52000
bob finance 61000
carol sales 58000
;
run;

data bonus;
  set employees;
  bonus = salary * 0.10;
run;

proc sort data=bonus;
  by dept;
run;

proc print data=bonus;
run;
