package com.raisakitchen.management;
import java.net.*;import javax.net.ssl.*;import java.security.cert.*;
public class ConnectionIssueTest {
 static void check(String expected,String stage,Throwable e){String actual=ConnectionIssue.classify(stage,e);if(!expected.equals(actual))throw new AssertionError(actual);}
 public static void main(String[] args)throws Exception{check("TCP_TIMEOUT","TCP",new SocketTimeoutException());check("TCP_FAILED","TCP",new ConnectException());check("TLS_FAILED","TLS",new SSLHandshakeException("test"));check("PIN_MISMATCH","TLS",new SSLHandshakeException("test").initCause(new CertificateException(new ConnectionIssue("PIN_MISMATCH",null))));check("CERT_DATE","TLS",new CertificateException(new CertificateExpiredException()));check("NETWORK_PERMISSION","TCP",new SecurityException());check("RESPONSE_TIMEOUT","RESPONSE",new SocketTimeoutException());System.out.println("PASS: network error classification");}
}
