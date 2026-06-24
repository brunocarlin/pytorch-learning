import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import utils.helper_utils_2 as helper_utils

# Ensure reproducible results
torch.manual_seed(42)

# Set device dynamically (GPU if available, otherwise CPU)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# ==========================================
# 1. DATA PREPARATION & STORAGE
# ==========================================
# Raw dataset (kept on CPU as a central data store)
distances = torch.tensor([
    [1.0], [1.5], [2.0], [2.5], [3.0], [3.5], [4.0], [4.5], [5.0], [5.5],
    [6.0], [6.5], [7.0], [7.5], [8.0], [8.5], [9.0], [9.5], [10.0], [10.5],
    [11.0], [11.5], [12.0], [12.5], [13.0], [13.5], [14.0], [14.5], [15.0], [15.5],
    [16.0], [16.5], [17.0], [17.5], [18.0], [18.5], [19.0], [19.5], [20.0]
], dtype=torch.float32)

times = torch.tensor([
    [6.96], [9.67], [12.11], [14.56], [16.77], [21.7], [26.52], [32.47], [37.15], [42.35],
    [46.1], [52.98], [57.76], [61.29], [66.15], [67.63], [69.45], [71.57], [72.8], [73.88],
    [76.34], [76.38], [78.34], [80.07], [81.86], [84.45], [83.98], [86.55], [88.33], [86.83],
    [89.24], [88.11], [88.16], [91.77], [92.27], [92.13], [90.73], [90.39], [92.98]
], dtype=torch.float32)

# Global descriptive statistics
dist_mean, dist_std = distances.mean(), distances.std()
time_mean, time_std = times.mean(), times.std()

class DynamicDataset(Dataset):
    """Standard PyTorch Dataset for streaming raw samples to the GPU."""
    def __init__(self, x_data, y_data):
        self.x = x_data
        self.y = y_data
        
    def __len__(self):
        return len(self.x)
        
    def __getitem__(self, idx):
        # Return safely as shared tensors or clones
        return self.x[idx].detach().clone(), self.y[idx].detach().clone()

# Pin memory accelerates transferring CPU data to GPU inside the DataLoader loop
dataset = DynamicDataset(distances, times)
dataloader = DataLoader(dataset, batch_size=len(dataset), shuffle=False, pin_memory=True)

# ==========================================
# 2. MODEL & HARDWARE-ACCELERATED PIPELINES
# ==========================================
class FeaturePreprocessor(nn.Module):
    """A compilation-safe module to compute tensor normalizations."""
    def __init__(self, mean, std):
        super().__init__()
        self.mean = nn.Parameter(torch.as_tensor(mean), requires_grad=False)
        self.std = nn.Parameter(torch.as_tensor(std), requires_grad=False)

    def forward(self, x):
        return (x - self.mean) / self.std

# Instantiate and compile preprocessing blocks
dist_preprocessor = FeaturePreprocessor(dist_mean, dist_std).to(device)
time_preprocessor = FeaturePreprocessor(time_mean, time_std).to(device)

compiled_dist_prep = torch.compile(dist_preprocessor)
compiled_time_prep = torch.compile(time_preprocessor)

# Build the Neural Network Architecture
model = nn.Sequential(
    nn.Linear(1, 3),
    nn.ReLU(),
    nn.Linear(3, 1)
).to(device)

# Compile the model itself to fully leverage PyTorch 2 optimization kernels
compiled_model = torch.compile(model)

loss_function = nn.MSELoss()
optimizer = optim.SGD(compiled_model.parameters(), lr=0.01)

# ==========================================
# 3. HIGH-PERFORMANCE TRAINING LOOP
# ==========================================
print("Training initialized...")

for epoch in range(3000):
    for batch_x, batch_y in dataloader:
        optimizer.zero_grad()
        
        # 1. Fast host-to-device transfer
        batch_x = batch_x.to(device, non_blocking=True)
        batch_y = batch_y.to(device, non_blocking=True)
        
        # 2. Dynamic normalization via compiled PyTorch 2 kernels
        norm_x = compiled_dist_prep(batch_x)
        norm_y = compiled_time_prep(batch_y)
        
        # 3. Graph-optimized Forward + Backward pass
        outputs = compiled_model(norm_x)
        loss = loss_function(outputs, norm_y)
        loss.backward()
        optimizer.step()

    # Visual logging
    if (epoch + 1) % 200 == 0:
        helper_utils.plot_training_progress(
            epoch=epoch,
            loss=loss.cpu(),
            model=model.cpu(),             # Feed standard uncompiled model to CPU for matplotlib
            distances_norm=norm_x.cpu(),
            times_norm=norm_y.cpu()
        )
        # Instantly push model back onto active training device
        model.to(device)

print(f"\nTraining Complete. Final Loss: {loss.item():.6f}")

# ==========================================
# 4. INFERENCE & DECISION LOGIC
# ==========================================
model.to("cpu").eval()  # Set model to evaluation state safely on host CPU

with torch.no_grad():
    # Final data capture for plotting
    all_norm_distances = dist_preprocessor.to("cpu")(distances)
    helper_utils.plot_final_fit(model, distances, times, all_norm_distances, time_std, time_mean)

    # Singular prediction pipeline
    distance_to_predict = 5.1
    input_tensor = torch.tensor([[distance_to_predict]], dtype=torch.float32)
    
    # Run prediction entirely using uncompiled CPU structures for low latency
    norm_input = dist_preprocessor(input_tensor)
    pred_norm_time = model(norm_input)
    pred_actual_time = (pred_norm_time * time_std) + time_mean
    predicted_value = pred_actual_time.item()
    
    print(f"\nPrediction for a {distance_to_predict}-mile delivery: {predicted_value:.1f} minutes")
    
    if predicted_value > 45:
        print("Decision: Do NOT promise the delivery in under 45 minutes.")
    else:
        vehicle = "bike" if distance_to_predict <= 3 else "car"
        print(f"Decision: Yes, delivery is possible. Since the distance is {distance_to_predict} miles, use a {vehicle}.")


