import torch
import torch.nn as nn
import numpy as np
from loguru import logger

# Detect GPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


class FraudAutoencoder(nn.Module):
    """
    Autoencoder trained ONLY on normal transactions.
    High reconstruction error = anomaly = potential fraud.
    """

    def __init__(self, input_dim: int):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, 4),
        )

        self.decoder = nn.Sequential(
            nn.Linear(4, 8),
            nn.ReLU(),
            nn.Linear(8, 16),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(16, input_dim),
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

    def reconstruction_error(self, x: torch.Tensor) -> np.ndarray:
        self.eval()

        # Move tensor to GPU
        x = x.to(device)

        with torch.no_grad():
            reconstructed = self.forward(x)
            errors = torch.mean((x - reconstructed) ** 2, dim=1)

        # Move back to CPU before numpy conversion
        return errors.cpu().numpy()


def train_autoencoder(
    X_normal: np.ndarray,
    input_dim: int,
    epochs: int = 30,
    batch_size: int = 512,
    lr: float = 1e-3,
) -> FraudAutoencoder:

    model = FraudAutoencoder(input_dim).to(device)

    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()

    # Move dataset to GPU-ready tensors
    X_tensor = torch.FloatTensor(X_normal)

    dataset = torch.utils.data.TensorDataset(X_tensor, X_tensor)
    loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=True)

    logger.info(
        f"Training autoencoder for {epochs} epochs on {len(X_normal)} normal samples..."
    )

    model.train()

    for epoch in range(epochs):

        total_loss = 0

        for batch_x, batch_y in loader:

            # Move batch to GPU
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)

            optimizer.zero_grad()

            output = model(batch_x)

            loss = criterion(output, batch_y)

            loss.backward()

            optimizer.step()

            total_loss += loss.item()

        if (epoch + 1) % 10 == 0:
            avg_loss = total_loss / len(loader)
            logger.info(f"  Epoch [{epoch+1}/{epochs}] Loss: {avg_loss:.6f}")

    logger.info("✅ Autoencoder training complete")

    return model