package com.ufi.voicegateway;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;

/** Runs GatewayProtocol on a desktop JVM; driven by test_gateway_protocol_java.py. */
public final class GatewayProtocolProbe {
    public static void main(String[] args) throws Exception {
        if ("proof".equals(args[0])) {
            System.out.println(GatewayProtocol.authProof(
                    args[1], Integer.parseInt(args[2]), args[3], args[4]));
        } else if ("dial".equals(args[0])) {
            for (int index = 1; index < args.length; index++) {
                System.out.println("[" + GatewayProtocol.normalizeDialNumber(args[index]) + "]");
            }
        } else if ("lines".equals(args[0])) {
            InputStream input = new ByteArrayInputStream("one\r\ntwo\nlast".getBytes("UTF-8"));
            for (int index = 0; index < 3; index++) {
                System.out.println(GatewayProtocol.readLine(input, 16, 1000L));
            }
            try {
                GatewayProtocol.readLine(new ByteArrayInputStream(new byte[64]), 16, 1000L);
                System.out.println("accepted");
            } catch (IOException error) {
                System.out.println(error.getMessage());
            }
        } else if ("slow".equals(args[0])) {
            InputStream endless = new InputStream() {
                @Override
                public int read() throws IOException {
                    try {
                        Thread.sleep(20L);
                    } catch (InterruptedException error) {
                        throw new IOException(error);
                    }
                    return 'a';
                }
            };
            try {
                GatewayProtocol.readLine(endless, 100000, 200L);
                System.out.println("accepted");
            } catch (IOException error) {
                System.out.println(error.getMessage());
            }
        }
    }
}
