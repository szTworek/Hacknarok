from pathlib import Path

import torch
import torch.backends.cudnn as cudnn
import torchvision.transforms as transforms
from PIL import Image

from .repvgg import create_RepVGG_A0 as create

WEIGHTS_PATH = Path(__file__).resolve().parent / "weights" / "repvgg.pth"

model = create(deploy=True)

emotions = (
    "anger",
    "contempt",
    "disgust",
    "fear",
    "happy",
    "neutral",
    "sad",
    "surprise",
)


def init(device):
    global dev
    dev = device
    model.to(device)
    model.load_state_dict(torch.load(WEIGHTS_PATH.as_posix(), map_location=device))
    cudnn.benchmark = True
    model.eval()


def detect_emotion(images, conf=True):
    with torch.no_grad():
        normalize = transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
        )
        x = torch.stack(
            [
                transforms.Compose(
                    [
                        transforms.Resize(256),
                        transforms.CenterCrop(224),
                        transforms.ToTensor(),
                        normalize,
                    ]
                )(Image.fromarray(image))
                for image in images
            ]
        )
        y = model(x.to(dev))
        result = []
        for i in range(y.size()[0]):
            emotion = (max(y[i]) == y[i]).nonzero().item()
            label = f"{emotions[emotion]}{f' ({100 * y[i][emotion].item():.1f}%)' if conf else ''}"
            result.append([label, emotion])
    return result
