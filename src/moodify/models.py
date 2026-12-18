import hashlib
import json
import numpy as np

FILES = (
    "msd-musicnn-1.onnx",
    "msd-musicnn-1.json",
    "voice_instrumental-musicnn-msd-2.pb",
    "voice_instrumental-musicnn-msd-2.json",
)


def identity(folder):
    if folder is None or not all((folder / f).is_file() for f in FILES):
        return None
    return {f: hashlib.sha256((folder / f).read_bytes()).hexdigest() for f in FILES}


def patches(x):
    # Slaney mel triangles with unit area. 512 sample Hann, 256 hop.
    end = 15 + np.log(8) * 27 / np.log(6.4)
    m = np.linspace(0, end, 98)
    hz = np.where(m < 15, m * 200 / 3, 1000 * np.exp((m - 15) * np.log(6.4) / 27))
    d = np.diff(hz)
    slopes = hz[:, None] - np.linspace(0, 8000, 257)
    filters = np.maximum(
        0, np.minimum(-slopes[:-2] / d[:-1, None], slopes[2:] / d[1:, None])
    )
    filters *= 2 / (hz[2:] - hz[:-2])[:, None]
    size = 188 * 256
    x = np.pad(x, (0, max(0, size - len(x))))
    clips = [
        x[i : i + size]
        for i in np.linspace(0, len(x) - size, min(16, len(x) // size), dtype=int)
    ]
    frames = np.lib.stride_tricks.sliding_window_view(np.stack(clips), 512, axis=1)[
        :, ::256
    ]
    power = abs(np.fft.rfft(frames * np.hanning(512))) ** 2
    return np.log10(1 + 10000 * (power @ filters.T)).astype("float32")


def predict(x, folder):
    import onnxruntime as ort
    import openvino as ov

    frames = patches(x)
    session = ort.InferenceSession(
        str(folder / FILES[0]), providers=["CPUExecutionProvider"]
    )
    tags, vectors = session.run(
        ["activations", "embeddings"], {"melspectrogram": frames}
    )
    labels = json.loads((folder / FILES[1]).read_text())["classes"]
    scores = dict(zip(labels, tags.mean(0).tolist()))
    core = ov.Core()
    graph = core.read_model(str(folder / FILES[2]))
    model = ov.Model([graph.output("model/Sigmoid:0")], graph.get_parameters())
    model.reshape([1, 187, 96])
    infer = core.compile_model(model, "CPU", {"INFERENCE_PRECISION_HINT": "f32"})
    classes = json.loads((folder / FILES[3]).read_text())["classes"]
    voice = np.mean([infer([patch[None]])[0][0].copy() for patch in frames], axis=0)
    return dict(
        embedding=vectors.mean(0).tolist(),
        presence_scores={
            **dict(zip(classes, voice.tolist())),
            "guitar": scores["guitar"],
        },
        patches=len(frames),
    )
