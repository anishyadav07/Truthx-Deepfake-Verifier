# E-Raksha — Agentic Deepfake Detection: System Specification

## 1. Purpose
Build an agentic AI system that autonomously identifies, analyses, and responds to deepfake audio/video content in real-time across operational, tactical and open-source environments. The system must prioritize accuracy, low latency, security, and auditable responses suitable for cybersecurity/hackathon demos and later production use.

## 2. Scope & Use Cases
- Operational (internal): monitor enterprise communications and flag manipulated media for SOC analysts.
- Tactical (field): rapid triage of incoming media to identify misinformation or manipulated evidence.
- Open-source monitoring: scan public streams, social platforms, and OSINT feeds for potential deepfakes.

## 3. Threat Model
- Adversary goal: produce audio/video that appears authentic to humans and detection models.
- Attack vectors: face/voice swaps, synthetic full-body videos, editing/manipulation, adversarial perturbations, metadata spoofing.
- Constraints: attackers may use high-quality generative models and post-processing.

## 4. Success Criteria (initial targets)
- Detection accuracy: AUC >= 0.90 on benchmark synthetic vs authentic test sets (goal for later fine-tuning).
- Precision/Recall: precision >= 0.85 at recall >= 0.80 for high-priority alerts (tunable threshold).
- Latency: end-to-end detection for a 720p frame ≤ 150ms (per-frame pipeline), per-stream average latency ≤ 500ms.
- Throughput: support N concurrent streams (target 10 for prototype; scalable with k8s).
- Explainability: return per-modality scores and evidence (frames, spectrogram snippets, metadata differences).

## 5. Data Strategy
- Sources: public deepfake datasets (FaceForensics++, DFDC), synthetic generators, benign corpora (YouTube/VoxCeleb), internal labeled examples.
- Labeling: maintain provenance, versioning; human-in-the-loop for ambiguous cases; label attributes (face-swap, lip-sync, edit, compression).
- Augmentations: compression, re-encoding, scaling, color adjustments, added noise, adversarial examples.
- Storage: encrypted object store with access control and retention policy.

## 6. High-Level Architecture
1. Ingest Layer: real-time stream connectors (RTSP/WebRTC) and batch uploader (HTTP). Handles auth, rate-limiting, and chunking.
2. Preprocessing: frame extractor, face/voice region detector, audio extraction, spectrogram creation, metadata extraction.
3. Per-modality Detectors:
   - Video-frame model: spatial CNN (forensics) + temporal model (3D CNN / transformer) for sequence anomalies.
   - Audio model: spectrogram-based CNN + voice synthesis detectors (speaker embedding consistency checks).
   - Metadata & Forensics heuristics: Laplacian noise, EXIF, encoding fingerprints.
4. Fusion Module: multimodal fusion that combines per-modality probabilities and context (captions, time, source) to final score.
5. Inference API: low-latency service returning scores, evidence, and recommended action.
6. Agentic Responder: rules + policy engine to auto-flag, notify SOC, or quarantine content; supports human override and audit logs.
7. Dashboard & Alerts: incident view, replay, explainability artifacts, exportable report.

## 7. Privacy & Security
- Encrypt media at rest and in transit (TLS, AES-256).
- Data retention policy and selective storage for only flagged incidents.
- Access control (RBAC) and audit logs.
- Option: local-only processing (edge deployment) to meet privacy constraints.

## 8. Evaluation Plan & Metrics
- Offline: ROC, PR, confusion matrices on held-out datasets; per-attack-type evaluation.
- Online: latency, throughput, false-positive/negative rate, operator feedback loop metrics.

## 9. Milestones (4-week prototype plan)
- Week 0 (this stage): finalize spec and minimal infra, dataset assembly plan.
- Week 1: ingest + preprocessing + simple heuristics; basic UI integration (upload and live playback).
- Week 2: prototype per-modality models (heuristic + small DL models) and a simple fusion function.
- Week 3: integrate real-time ingestion for 1 stream, end-to-end detection, logging, and dashboard updates.
- Week 4: evaluation, tuning, demo script, and deployment containerization (Docker).

## 10. Risks & Mitigations
- Risk: lack of labeled high-quality adversarial examples → mitigation: synthetic generation and human labeling.
- Risk: high false positive rate → mitigation: conservative thresholds and human triage path.
- Risk: compute constraints → mitigation: edge-first heuristic + optional cloud offload.

## 11. Next immediate actions (for implementation)
1. Build dataset manifest and download initial benchmark datasets (DFDC, FaceForensics++).
2. Implement preprocessing pipelines (frame extraction, audio spectrograms, metadata extraction).
3. Prototype simple per-modality detectors (heuristic + tiny CNN for images and audio).
4. Implement lightweight fusion (weighted average + calibrated threshold) and add explainability outputs.

---
This spec is committed to `docs/spec.md`. Next I will start Task 2: create the data collection manifest and scripts to download/process benchmark datasets. Proceed?