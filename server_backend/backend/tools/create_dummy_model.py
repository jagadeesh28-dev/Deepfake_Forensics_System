import os
import sys

# Ensure backend root is in sys.path for relocated tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import torch
import torch.nn as nn
import os

os.makedirs("app/ai/models", exist_ok=True)

# Build a simple sequential model using PyTorch built-ins to avoid unpickling errors
model = nn.Sequential(
    nn.Flatten(),
    nn.Linear(3 * 299 * 299, 1)
)

# Output is roughly: out = mean(x) * 10 - 5
# If mean(x) = 0.8 (bright) -> out = 3.0 -> sigmoid(3) = 0.95 (Deepfake)
# If mean(x) = 0.2 (dark)   -> out = -3.0 -> sigmoid(-3) = 0.04 (Normal)
model[1].weight.data.fill_(10.0 / (3 * 299 * 299))
model[1].bias.data.fill_(-5.0)

torch.save(model, "app/ai/models/xception.pt")
print("Dummy model created.")
