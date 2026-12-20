package com.bookenglish.eink;

import android.content.res.AssetManager;
import android.util.Base64;

import org.conscrypt.Conscrypt;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URL;
import java.security.GeneralSecurityException;
import java.security.KeyStore;
import java.security.Provider;
import java.security.cert.CertificateFactory;

import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLSocketFactory;
import javax.net.ssl.TrustManagerFactory;

/**
 * Secure connections. Android 4.2 knows neither the ciphers nor the certificates of today's internet,
 * so the app brings its own: the Conscrypt library and Mozilla's list of certificate authorities.
 */
final class Net {
	private static SSLSocketFactory sockets;

	private Net() {
	}

	private static synchronized SSLSocketFactory sockets(AssetManager assets) throws IOException {
		if (sockets == null) {
			try {
				Provider p = Conscrypt.newProvider();
				KeyStore store = KeyStore.getInstance(KeyStore.getDefaultType());
				store.load(null, null);
				CertificateFactory reader = CertificateFactory.getInstance("X.509", p);
				ByteArrayOutputStream list = new ByteArrayOutputStream();
				copy(assets.open("cacert.pem"), list, 4 << 20);
				int n = 0;
				for (String part : list.toString("UTF-8").split("-----BEGIN CERTIFICATE-----")) { // there are remarks in between
					int end = part.indexOf("-----END");
					if (end > 0) {
						store.setCertificateEntry("ca" + n++, reader.generateCertificate(new ByteArrayInputStream(Base64.decode(part.substring(0, end), Base64.DEFAULT))));
					}
				}
				// the checking itself is done by Android: that part of Conscrypt needs Android 7
				TrustManagerFactory trust = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
				trust.init(store);
				SSLContext context = SSLContext.getInstance("TLS", p);
				context.init(null, trust.getTrustManagers(), null);
				sockets = context.getSocketFactory();
			} catch (GeneralSecurityException | UnsatisfiedLinkError e) {
				throw new IOException("no secure connection", e);
			}
		}
		return sockets;
	}

	/** Opens an address, following redirections. Only https is used. */
	private static HttpsURLConnection open(AssetManager assets, String address) throws IOException {
		URL url = new URL(address);
		for (int i = 0; i < 6; i++) {
			if (url.getProtocol().equals("http")) {
				url = new URL("https", url.getHost(), url.getFile());
			}
			HttpsURLConnection c = (HttpsURLConnection) url.openConnection();
			c.setSSLSocketFactory(sockets(assets));
			c.setInstanceFollowRedirects(false);
			c.setConnectTimeout(20000);
			c.setReadTimeout(30000);
			c.setRequestProperty("User-Agent", "BookEnglish/1.1 (e-book reader)");
			int code = c.getResponseCode();
			if (code == 200) {
				return c;
			}
			String to = c.getHeaderField("Location");
			int pause = c.getHeaderFieldInt("Retry-After", 5);
			c.disconnect();
			if (code == 429 && i == 0) { // too many questions in a short time
				try {
					Thread.sleep(1000L * Math.max(1, Math.min(pause, 15)));
				} catch (InterruptedException e) {
					throw new IOException(e);
				}
				continue;
			}
			if (code < 300 || code > 399 || to == null) {
				throw new IOException("answer " + code + " from " + url);
			}
			url = new URL(url, to);
		}
		throw new IOException("too many redirections");
	}

	static String text(AssetManager assets, String address) throws IOException {
		ByteArrayOutputStream out = new ByteArrayOutputStream();
		copy(open(assets, address), out, 4 << 20);
		return out.toString("UTF-8");
	}

	/** Fails when the file is cut off, so that no damaged book is kept. */
	static void file(AssetManager assets, String address, File to) throws IOException {
		FileOutputStream out = new FileOutputStream(to);
		try {
			HttpsURLConnection c = open(assets, address);
			long want = c.getContentLength(), got = copy(c, out, 300L << 20);
			if (want > 0 && got != want) {
				throw new IOException("got " + got + " of " + want + " bytes");
			}
		} finally {
			out.close();
		}
	}

	private static long copy(HttpsURLConnection c, OutputStream out, long most) throws IOException {
		try {
			return copy(c.getInputStream(), out, most);
		} finally {
			c.disconnect();
		}
	}

	private static long copy(InputStream in, OutputStream out, long most) throws IOException {
		try {
			byte[] part = new byte[16384];
			long all = 0;
			for (int n; (n = in.read(part)) > 0;) {
				all += n;
				if (all > most) {
					throw new IOException("too large");
				}
				out.write(part, 0, n);
			}
			return all;
		} finally {
			in.close();
		}
	}
}
