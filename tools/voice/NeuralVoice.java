package com.godot.game;

import android.content.Context;
import android.content.res.AssetManager;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import android.util.Log;

import com.k2fsa.sherpa.onnx.GeneratedAudio;
import com.k2fsa.sherpa.onnx.GenerationConfig;
import com.k2fsa.sherpa.onnx.OfflineTts;
import com.k2fsa.sherpa.onnx.OfflineTtsConfig;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CancellationException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/**
 * The voice inside the app: Supertonic 3 run by sherpa-onnx, without a network.
 * scripts/speaker.gd calls the public methods and reads status() in every frame.
 */
public final class NeuralVoice {
	public static final int LOADING = 0, PLAYING = 1, ENDED = 2, FAILED = 3;
	private static final String DIR = "voice/";
	private static final int PIECE = 140; // letters made in one go; long sentences would take too long to begin

	private static final ExecutorService maker = Executors.newSingleThreadExecutor(r -> new Thread(r, "voice-maker"));
	private static final ExecutorService player = Executors.newSingleThreadExecutor(r -> new Thread(r, "voice-player"));
	private static final Map<String, Future<short[]>> made = new HashMap<>(); // sentences made ahead of time
	private static volatile AssetManager assets;
	private static OfflineTts tts; // used by the maker thread only
	private static volatile int rate = 44100;
	private static volatile int wanted = -1; // id of the sentence to be heard, -1 for silence
	private static volatile int state = LOADING;
	private static volatile int place = 0;

	/** Returns whether this build contains the voice. */
	public static boolean init(Context context) {
		return init(context.getAssets());
	}

	static boolean init(AssetManager from) {
		try {
			from.open(DIR + "tts.json").close();
			assets = from;
			return true;
		} catch (java.io.IOException e) {
			return false;
		}
	}

	/** Stops what is being said and speaks `text`. */
	public static void speak(int id, String text, String lang, int voice, float speed) {
		List<int[]> pieces = pieces(text);
		List<Future<short[]>> sound = new ArrayList<>();
		for (int[] p : pieces) {
			sound.add(make(text.substring(p[0], p[1]), lang, voice, speed));
		}
		state = LOADING;
		place = 0;
		wanted = id;
		player.execute(() -> play(id, pieces, sound));
	}

	/** Makes a sentence that will be needed soon. */
	public static void prepare(String text, String lang, int voice, float speed) {
		for (int[] p : pieces(text)) {
			make(text.substring(p[0], p[1]), lang, voice, speed);
		}
	}

	public static void stop() {
		wanted = -1;
		synchronized (made) { // keep what is finished: after a pause the sentence starts again
			made.values().removeIf(f -> f.cancel(false) || f.isCancelled());
		}
	}

	/** "id state place": place is the number of letters that have been heard. */
	public static String status() {
		return wanted + " " + state + " " + place;
	}

	static List<int[]> pieces(String text) {
		List<int[]> out = new ArrayList<>();
		int from = 0;
		while (text.length() - from > PIECE) {
			int cut = -1;
			for (int i = from + PIECE; i > from + PIECE / 3 && cut < 0; i--) {
				if (",;:、，—".indexOf(text.charAt(i - 1)) >= 0 && (i >= text.length() || text.charAt(i) <= ' ' || text.charAt(i - 1) > 127)) {
					cut = i;
				}
			}
			for (int i = from + PIECE; i > from && cut < 0; i--) {
				if (text.charAt(i) <= ' ') {
					cut = i;
				}
			}
			if (cut < 0) {
				cut = from + PIECE;
				if (Character.isLowSurrogate(text.charAt(cut))) {
					cut--;
				}
			}
			out.add(new int[] { from, cut });
			from = cut;
		}
		out.add(new int[] { from, text.length() });
		return out;
	}

	static Future<short[]> make(String text, String lang, int voice, float speed) {
		String key = lang + voice + " " + speed + " " + text;
		synchronized (made) {
			Future<short[]> f = made.get(key);
			if (f == null) {
				if (made.size() > 24) {
					made.values().removeIf(Future::isDone);
				}
				f = maker.submit(() -> generate(text, lang, voice, speed));
				made.put(key, f);
			}
			return f;
		}
	}

	private static short[] generate(String text, String lang, int voice, float speed) {
		if (text.codePoints().noneMatch(Character::isLetterOrDigit)) {
			return new short[rate / 5];
		}
		long t = System.nanoTime();
		if (tts == null) {
			tts = load();
			rate = tts.sampleRate();
			Log.i("NeuralVoice", "loaded in " + (System.nanoTime() - t) / 1000000 + " ms");
			t = System.nanoTime();
		}
		GenerationConfig c = new GenerationConfig();
		c.setSid(voice);
		c.setSpeed(speed);
		c.setNumSteps(8);
		c.setExtra(Collections.singletonMap("lang", lang));
		GeneratedAudio a = tts.generateWithConfig(text, c);
		float[] s = a.getSamples();
		int start = 0, end = s.length; // the silence around the words differs; make it even
		while (start < end && Math.abs(s[start]) < 0.01f) {
			start++;
		}
		while (end > start && Math.abs(s[end - 1]) < 0.01f) {
			end--;
		}
		start = Math.max(0, start - rate / 20);
		end = Math.min(s.length, end + rate / 12);
		short[] out = new short[end - start];
		for (int i = 0; i < out.length; i++) {
			out[i] = (short) (Math.max(-1f, Math.min(1f, s[start + i] * 1.6f)) * 32767);
		}
		Log.i("NeuralVoice", text.length() + " letters, " + out.length * 1000L / rate + " ms of sound in " + (System.nanoTime() - t) / 1000000 + " ms");
		return out;
	}

	private static OfflineTts load() {
		OfflineTtsConfig c = new OfflineTtsConfig();
		c.getModel().setNumThreads(4);
		c.getModel().getSupertonic().setDurationPredictor(DIR + "duration_predictor.int8.onnx");
		c.getModel().getSupertonic().setTextEncoder(DIR + "text_encoder.int8.onnx");
		c.getModel().getSupertonic().setVectorEstimator(DIR + "vector_estimator.int8.onnx");
		c.getModel().getSupertonic().setVocoder(DIR + "vocoder.int8.onnx");
		c.getModel().getSupertonic().setTtsJson(DIR + "tts.json");
		c.getModel().getSupertonic().setUnicodeIndexer(DIR + "unicode_indexer.bin");
		c.getModel().getSupertonic().setVoiceStyle(DIR + "voice.bin");
		return new OfflineTts(assets, c);
	}

	private static void play(int id, List<int[]> pieces, List<Future<short[]>> sound) {
		AudioTrack track = null;
		try {
			int total = 0;
			for (int n = 0; n < pieces.size(); n++) {
				short[] s = sound.get(n).get();
				if (id != wanted) {
					return;
				}
				if (track == null) {
					track = open();
					track.play();
					state = PLAYING;
				}
				int gap = n + 1 < pieces.size() ? rate / 10 : rate / 4; // a breath after the sentence
				short[] all = java.util.Arrays.copyOf(s, s.length + gap);
				int before = total;
				for (int i = 0; i < all.length;) {
					if (id != wanted) {
						return;
					}
					int wrote = track.write(all, i, Math.min(1024, all.length - i));
					if (wrote < 0) {
						throw new IllegalStateException("AudioTrack error " + wrote);
					}
					i += wrote;
					total += wrote;
					mark(track, before, s.length, pieces.get(n));
				}
			}
			int[] last = pieces.get(pieces.size() - 1);
			int length = sound.get(pieces.size() - 1).get().length;
			track.stop(); // plays the rest, even when the buffer is not full
			long until = System.nanoTime() + 2000000000L;
			while (id == wanted && track.getPlaybackHeadPosition() < total - rate / 20 && System.nanoTime() < until) {
				mark(track, total - rate / 4 - length, length, last);
				Thread.sleep(8);
			}
			finish(id, ENDED);
		} catch (CancellationException e) {
			finish(id, FAILED);
		} catch (Throwable e) {
			Log.e("NeuralVoice", "cannot speak", e);
			finish(id, FAILED);
		} finally {
			if (track != null) {
				track.pause();
				track.flush();
				track.release();
			}
		}
	}

	private static void mark(AudioTrack track, int before, int length, int[] piece) {
		float part = Math.max(0f, Math.min(1f, (track.getPlaybackHeadPosition() - before) / (float) Math.max(1, length)));
		place = Math.max(place, piece[0] + (int) ((piece[1] - piece[0]) * part));
	}

	private static void finish(int id, int how) {
		if (id == wanted) {
			state = how;
		}
	}

	private static AudioTrack open() {
		int size = Math.max(rate / 5, AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT));
		return new AudioTrack.Builder()
				.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
				.setAudioFormat(new AudioFormat.Builder().setSampleRate(rate).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build())
				.setBufferSizeInBytes(size)
				.build();
	}
}
