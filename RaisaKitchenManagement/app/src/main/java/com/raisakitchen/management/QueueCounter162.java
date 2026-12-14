package com.raisakitchen.management;
import java.util.Map;
final class QueueCounter162 {
 static boolean validDay(String s){try{return s!=null&&java.time.LocalDate.parse(s).toString().equals(s);}catch(java.time.DateTimeException invalid){return false;}}
 static void observe(Map<String,Long> maxima,String day,String queue){if(queue==null||!queue.matches("[0-9]+"))return;try{long n=Long.parseLong(queue);if(n>0)maxima.merge(day,n,Math::max);}catch(NumberFormatException invalid){/* Non-representable historical token cannot collide with a newly issued long token. */}}
 static long next(long previous){if(previous<0||previous==Long.MAX_VALUE)throw new IllegalArgumentException("Invalid or exhausted daily order counter; contact administrator");return previous+1;}
}
