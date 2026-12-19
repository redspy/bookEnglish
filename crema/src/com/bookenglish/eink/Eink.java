package com.bookenglish.eink;

import android.util.Log;
import android.view.View;

import java.lang.reflect.Method;

/** Cleans the electronic paper. Rockchip readers have a hidden method for it; elsewhere nothing happens. */
final class Eink {
	private static Method request;
	private static Object full;

	static {
		try {
			Class<?> mode = Class.forName("android.view.View$EINK_MODE");
			request = View.class.getMethod("requestEpdMode", mode, boolean.class);
			for (Object o : mode.getEnumConstants()) {
				if (o.toString().equals("EPD_FULL")) {
					full = o;
				}
			}
		} catch (ClassNotFoundException | NoSuchMethodException e) {
			Log.i("BookEnglish", "no electronic paper");
		}
	}

	private Eink() {
	}

	/** The next picture of the screen replaces the old one completely, which removes its shadows. */
	static void clean(View v) {
		if (full != null) {
			try {
				request.invoke(v, full, true);
			} catch (IllegalAccessException | java.lang.reflect.InvocationTargetException e) {
				Log.w("BookEnglish", "cannot clean the screen", e);
			}
		}
		v.invalidate();
	}
}
