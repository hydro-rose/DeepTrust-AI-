# DeepTrust AI — Decoupled Architecture

DeepTrust AI has been separated into a professional Frontend and Backend structure for better scalability and maintenance.

## 📁 Project Structure

```text
/deeptrust
  ├── /backend          # Python FastAPI Backend
  │   ├── main.py       # API Endpoints & Server
  │   ├── analyzer.py   # Detection Logic (Neural Simulation)
  │   ├── database.py   # Supabase Integration
  │   └── .env          # API Keys & Configuration
  ├── /frontend         # Web Frontend
  │   ├── index.html    # Main UI
  │   ├── style.css     # Premium Styling
  │   └── script.js     # API Interaction Logic
  └── README.md         # This file
```

## 🚀 Getting Started

### 1. Start the Backend
Navigate to the backend directory and start the FastAPI server:

```bash
cd backend
# Install dependencies if needed
pip install fastapi uvicorn supabase python-dotenv
# Run the server
python main.py
```
The backend will run on `http://127.0.0.1:8000`.

### 2. Launch the Frontend
Simply open `frontend/index.html` in any modern web browser. 

The frontend uses standard `fetch` API to communicate with the local backend. Ensure the backend is running before starting an analysis.

## 🛠️ Features
- **FastAPI Backend**: Robust asynchronous API handling file uploads and analysis.
- **Deeper Analysis**: Moved detection logic to the server side, allowing for more complex neural network simulations.
- **Supabase Sync**: Scan results are automatically synced to the Supabase cloud database if configured.
- **Premium UI**: Stunning dark-mode interface with progress tracking and detailed authenticity reports.

## 📡 API Endpoints
- `POST /analyze`: Advanced forensic pipeline returning trust scores and manipulation signals.
- `GET /history`: Retrieves full investigation history for a user.

## 🛡️ Future Robustness Roadmap

To further improve deepfake detection accuracy, we recommend:

1. **Ensemble Multi-Model Architectures**: Combine EfficientNet (spatial), TemporalNet (temporal), and MesoNet architectures. Use a "Voting" or "Stacking" regressor to aggregate final scores.
2. **Temporal Consistency Matrices**: For video, analyze the "jitter" in identity vectors across 150+ frames. Real humans have highly consistent biometric hashes; GANs exhibit subtle "identity vector drift."
3. **C2PA Provenance Integration**: Implement the Coalition for Content Provenance and Authenticity (C2PA) standard to sign authentic media at the point of capture using hardware keystores.
4. **Adversarial Noise Training**: Train models against "cloaked" deepfakes that use adversarial noise to fool detection networks.
5. **Frequency Domain (DCT) Analysis**: Deepen the analysis of Discrete Cosine Transform coefficients to find "spectral fingerprints" left by GAN upsampling layers.
