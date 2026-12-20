package com.godot.game;

import android.content.Context;
import android.graphics.ImageFormat;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.hardware.display.DisplayManager;
import android.media.Image;
import android.media.ImageReader;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Log;
import android.util.Range;
import android.util.Size;
import android.view.Display;
import android.view.Surface;

import java.nio.ByteBuffer;
import java.util.Collections;

/**
 * Turns pages with a hand waved in front of the front camera. The pictures stay in memory and are thrown away
 * at once. scripts/reader_view.gd calls start() and stop() and asks take() a few times a second.
 */
public final class HandWave {
	private static final int W = 32, H = 24; // size of the grey picture that is compared
	private static final Object lock = new Object();
	private static HandlerThread thread;
	private static CameraDevice camera;
	private static ImageReader reader;
	private static volatile int found;
	private static volatile String status = "off";

	public static String status() {
		return status;
	}

	/** NEXT, PREVIOUS or 0 for a wave seen since the last call. */
	public static int take() {
		int f = found;
		found = 0;
		return f;
	}

	public static void start(Context context, int sensitivity) {
		synchronized (lock) {
			if (thread != null)
				return;
			status = "starting";
			thread = new HandlerThread("hand-wave");
			thread.start();
		}
		Handler handler = new Handler(thread.getLooper());
		handler.post(() -> open(context.getApplicationContext(), sensitivity, handler));
	}

	public static void stop() {
		synchronized (lock) {
			if (thread == null)
				return;
			HandlerThread t = thread;
			thread = null;
			new Handler(t.getLooper()).post(() -> {
				if (camera != null)
					camera.close();
				if (reader != null)
					reader.close();
				camera = null;
				reader = null;
				t.quitSafely();
			});
			status = "off";
		}
	}

	private static void open(Context context, int sensitivity, Handler handler) {
		try {
			CameraManager cm = (CameraManager) context.getSystemService(Context.CAMERA_SERVICE);
			String id = null;
			for (String c : cm.getCameraIdList())
				if (id == null && cm.getCameraCharacteristics(c).get(CameraCharacteristics.LENS_FACING) == CameraCharacteristics.LENS_FACING_FRONT)
					id = c;
			if (id == null) {
				status = "no camera";
				return;
			}
			CameraCharacteristics info = cm.getCameraCharacteristics(id);
			int sensor = info.get(CameraCharacteristics.SENSOR_ORIENTATION);
			Size size = null;
			for (Size s : info.get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP).getOutputSizes(ImageFormat.YUV_420_888))
				if (s.getWidth() >= 160 && s.getHeight() >= 120 && (size == null || s.getWidth() * s.getHeight() < size.getWidth() * size.getHeight()))
					size = s;
			Range<Integer> fps = null; // the slowest speed that still sees a quick hand: less battery
			for (Range<Integer> r : info.get(CameraCharacteristics.CONTROL_AE_AVAILABLE_TARGET_FPS_RANGES))
				if (r.getUpper() >= 15 && (fps == null || r.getUpper() < fps.getUpper() || r.getUpper().equals(fps.getUpper()) && r.getLower() < fps.getLower()))
					fps = r;
			Range<Integer> speed = fps;
			Wave wave = new Wave(W, H);
			wave.sensitivity = sensitivity;
			Display display = ((DisplayManager) context.getSystemService(Context.DISPLAY_SERVICE)).getDisplay(Display.DEFAULT_DISPLAY);
			byte[] grey = new byte[W * H];
			ImageReader r = ImageReader.newInstance(size.getWidth(), size.getHeight(), ImageFormat.YUV_420_888, 2);
			reader = r;
			r.setOnImageAvailableListener(ir -> {
				try (Image image = ir.acquireLatestImage()) {
					if (image == null)
						return;
					shrink(image, grey);
					int rotation = display.getRotation() * 90;
					int f = wave.feed(grey, System.currentTimeMillis(), (720 - sensor - rotation) % 360);
					if (f != 0)
						found = f;
				} catch (RuntimeException e) {
					Log.w("HandWave", e);
				}
			}, handler);
			cm.openCamera(id, new CameraDevice.StateCallback() {
				@Override
				public void onOpened(CameraDevice device) {
					if (reader != r) { // stopped meanwhile
						device.close();
						return;
					}
					camera = device;
					try {
						CaptureRequest.Builder req = device.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);
						req.addTarget(r.getSurface());
						if (speed != null)
							req.set(CaptureRequest.CONTROL_AE_TARGET_FPS_RANGE, speed);
						device.createCaptureSession(Collections.singletonList(r.getSurface()), new CameraCaptureSession.StateCallback() {
							@Override
							public void onConfigured(CameraCaptureSession s) {
								try {
									s.setRepeatingRequest(req.build(), null, handler);
									status = "on";
								} catch (Exception e) {
									fail(e);
								}
							}

							@Override
							public void onConfigureFailed(CameraCaptureSession s) {
								status = "failed";
							}
						}, handler);
					} catch (Exception e) {
						fail(e);
					}
				}

				@Override
				public void onDisconnected(CameraDevice device) { // another app took the camera
					device.close();
					status = "busy";
				}

				@Override
				public void onError(CameraDevice device, int error) {
					device.close();
					status = "busy";
				}
			}, handler);
		} catch (Exception e) {
			fail(e);
		}
	}

	private static void fail(Exception e) {
		Log.w("HandWave", e);
		status = "failed";
	}

	/** The brightness plane, averaged into W x H blocks. */
	private static void shrink(Image image, byte[] out) {
		Image.Plane p = image.getPlanes()[0];
		ByteBuffer b = p.getBuffer();
		int row = p.getRowStride(), px = p.getPixelStride(), bw = image.getWidth() / W, bh = image.getHeight() / H;
		for (int y = 0; y < H; y++)
			for (int x = 0; x < W; x++) {
				int sum = 0, n = 0;
				for (int yy = 0; yy < bh; yy += 2)
					for (int xx = 0; xx < bw; xx += 2) {
						sum += b.get((y * bh + yy) * row + (x * bw + xx) * px) & 255;
						n++;
					}
				out[y * W + x] = (byte) (sum / Math.max(1, n));
			}
	}
}
