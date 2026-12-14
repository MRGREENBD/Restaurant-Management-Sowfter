package com.raisakitchen.management;
import javax.net.ssl.*;import java.net.*;import java.io.*;
public class DiagnosticPolicyTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
 check(!DiagnosticPolicy.usbSelected("LAN","/dev/bus/usb/1"));check(!DiagnosticPolicy.usbSelected("USB","  "));check(DiagnosticPolicy.usbSelected("USB","/dev/bus/usb/1"));
 check(!DiagnosticPolicy.passphraseValid("            "));check(DiagnosticPolicy.passphraseValid("abcdefghijkl"));check(!DiagnosticPolicy.passphraseValid("a".repeat(257)));
 check(DiagnosticPolicy.action("secret-password").equals("other"));check(DiagnosticPolicy.reason(new IllegalArgumentException("secret-password")).equals("INVALID_INPUT"));
 check(ConnectionIssue.classify("TLS",new SSLHandshakeException("bad_certificate")).equals("TLS_CERT_REJECTED"));check(ConnectionIssue.classify("TLS",new SocketTimeoutException()).equals("TLS_TIMEOUT"));check(ConnectionIssue.classify("TLS",new EOFException()).equals("TLS_PEER_CLOSED"));check(ConnectionIssue.classify("TLS",new SSLHandshakeException("no shared cipher")).equals("TLS_NEGOTIATION"));check(!ConnectionIssue.rediscover("RESPONSE_TIMEOUT"));check(!ConnectionIssue.rediscover("CERT_DATE"));check(ConnectionIssue.rediscover("TLS_FAILED"));System.out.println("PASS: input validation, redacted reason codes and safe network retry classification");}
}
