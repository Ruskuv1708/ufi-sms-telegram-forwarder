package com.ufi.voicegateway;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.Charset;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Wire-format helpers. No Android classes here, so tests can run on a plain JVM. */
final class GatewayProtocol {
    static final String AUTH_DOMAIN = "UFI-AUTH-2";
    static final Charset UTF8 = Charset.forName("UTF-8");

    private GatewayProtocol() {
    }

    /**
     * Reads one line within a total time budget. The socket timeout only limits the gap between
     * bytes, so without the budget a client could hold a connection slot by trickling data.
     */
    static String readLine(InputStream input, int maximum, long budgetMs) throws IOException {
        long startedAt = System.nanoTime();
        byte[] buffer = new byte[maximum];
        int length = 0;
        while (length < buffer.length) {
            int value = input.read();
            if (value < 0 || value == '\n') {
                break;
            }
            if (value != '\r') {
                buffer[length++] = (byte) value;
            }
            if (System.nanoTime() - startedAt > budgetMs * 1000000L) {
                throw new IOException("line took too long");
            }
        }
        if (length == buffer.length) {
            throw new IOException("line too long");
        }
        return new String(buffer, 0, length, UTF8);
    }

    static String authProof(String token, int port, String nonce, String binding)
            throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(token.getBytes(UTF8), "HmacSHA256"));
        return toHex(mac.doFinal(
                (AUTH_DOMAIN + "\n" + port + "\n" + nonce + "\n" + binding)
                        .getBytes(UTF8)));
    }

    static String toHex(byte[] value) {
        StringBuilder result = new StringBuilder(value.length * 2);
        for (byte item : value) {
            int unsigned = item & 0xff;
            if (unsigned < 16) {
                result.append('0');
            }
            result.append(Integer.toHexString(unsigned));
        }
        return result.toString();
    }

    static String normalizeDialNumber(String rawNumber) {
        StringBuilder normalized = new StringBuilder();
        String value = rawNumber == null ? "" : rawNumber.trim();
        for (int index = 0; index < value.length(); index++) {
            char character = value.charAt(index);
            if (character >= '0' && character <= '9') {
                normalized.append(character);
            } else if (character == '+' && normalized.length() == 0) {
                normalized.append(character);
            } else if (character == ' ' || character == '-' || character == '('
                    || character == ')' || character == '.') {
                continue;
            } else {
                return "";
            }
        }
        int digitCount = normalized.length();
        if (digitCount > 0 && normalized.charAt(0) == '+') {
            digitCount--;
        }
        if (digitCount < 6 || digitCount > 20) {
            return "";
        }
        return normalized.toString();
    }

    static String jsonEscape(String value) {
        if (value == null) {
            return "";
        }
        return value.replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\r", "")
                .replace("\n", "");
    }
}
