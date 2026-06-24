import torch
import torch.nn as nn
import torch.optim as optim

# Distances in miles
distances = torch.tensor([[1.0], [2.0], [3.0], [4.0]],dtype=torch.float32)

# Delivery in minutes
times = torch.tensor([[6.96], [12.11], [16.77], [22.21]],dtype=torch.float32)

# Define the model
model = nn.Sequential(nn.Linear(1, 1))

# Define the loss function and optimizer
loss_function = nn.MSELoss()
optimizer = optim.SGD(model.parameters(), lr=0.01)

# Training loop
for epoch in range(500):
    # 0. Reset the optimizer
    optimizer.zero_grad()
    # 1. Make Predictions
    predictions = model(distances)
    # 2. Calculate the loss - how bad was this guess?
    loss = loss_function(predictions, times)
    # 3. Calculate adjustments
    loss.backward()
    # 4. Update the Model
    optimizer.step()


