import numpy as np
import streamlit as st
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.datasets import load_wine
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, f1_score

st.set_page_config(page_title="Wine Classifier Prediction", layout="wide", page_icon="🍷")



class WineClassifierNN(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(WineClassifierNN, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_dim, hidden_dim)
        self.out = nn.Linear(hidden_dim, num_classes)
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        x = self.relu(x)
        x = self.out(x)

        return x


@st.cache_resource(show_spinner="training the model...")
def get_trained_artifacts():
    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    wine = load_wine()
    X, y = wine.data, wine.target
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    train_dataset = TensorDataset(
        torch.tensor(X_train_scaled, dtype=torch.float32), torch.tensor(y_train, dtype=torch.long)
    )

    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)

    model = WineClassifierNN(input_dim=X_train_scaled.shape[1], hidden_dim=16, num_classes=len(wine.target_names)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    for epoch in range(500):
        model.train()
        for batch_X, batch_y in train_loader:
            batch_X = batch_X.to(device)
            batch_y = batch_y.to(device)
            optimizer.zero_grad()
            outputs = model(batch_X)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        test_outputs = model(torch.tensor(X_test_scaled, dtype=torch.float32).to(device))
        _, preds = torch.max(test_outputs, 1)
        test_f1 = f1_score(y_test, preds.cpu().numpy(), average='macro')

    feature_stats = {
        "names": wine.feature_names,
        "mins": X.min(axis=0),
        "maxs": X.max(axis=0),
        "means": X.mean(axis=0),
        "target_names": wine.target_names
    }

    return model, scaler, device, test_f1, feature_stats

model, scaler, device, test_f1, feature_stats = get_trained_artifacts()

st.title("Wine Classifier Predictor 🍷")
st.markdown("This app predicts the class of wine based on its chemical properties using a neural network model trained on the Wine dataset.")

col1, col2, col3 = st.columns(3)

col1.metric("Test F1 Score", f"{test_f1:.4f}", help="F1 score of the model on the test set.")
col2.metric("architecture", "13 --> 16 --> 16 --> 3", help="Neural network architecture: Input layer (13 features) -> Hidden layer (16 neurons) -> Hidden layer (16 neurons) -> Output layer (3 classes).")
col3.metric("Computing Device", device.upper())

st.divider()

st.subheader("Input Wine Features")

with st.form("wine_input_form"):
    user_inputs = []
    cols = st.columns(3)

    for idx, feature_name in enumerate(feature_stats["names"]):
        with cols[idx % 3]:
            val = st.number_input(
                label=feature_name,
                min_value=float(feature_stats["mins"][idx]),
                max_value=float(feature_stats["maxs"][idx]),
                value=float(feature_stats["means"][idx]),
                step=0.01,
                format="%.2f",
            )
            user_inputs.append(val)
    submitted = st.form_submit_button("Predict Wine Class", type="primary", use_container_width=True)

if submitted:
    raw_features = np.array([user_inputs], dtype=np.float32)
    scaled_features = scaler.transform(raw_features)
    input_tensor = torch.tensor(scaled_features, dtype=torch.float32).to(device)
    model.eval()
    with torch.no_grad():
        logits = model(input_tensor)
        proabilities = torch.softmax(logits, dim=1).cpu().numpy()[0]
        predicted_idx = int(np.argmax(proabilities))
        predicted_class = feature_stats["target_names"][predicted_idx]

st.divider()

if submitted:
    st.subheader("Prediction Result")

    result_col1, result_col2 = st.columns(2)


    with result_col1:
        st.success(f"Predicted Wine Class: **{predicted_class}**")
        st.write(f"**Confidence:** {proabilities[predicted_idx] * 100:.2f}%")

    with result_col2:
        st.write("**Class Probabilities:**")
        st.bar_chart({feature_stats["target_names"][i]: proabilities[i] for i in range(len(proabilities))})