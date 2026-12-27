# K-Means Clustering and Machine Learning Lectures

Presentations for MAKAUT B.Tech CSE (Semester 7) students and Machine Learning beginners.

## K-Means Clustering (main topic)

**K-Means** is an unsupervised algorithm that divides data into K clusters: choose K, place K centroids,
assign each point to its nearest centroid, move each centroid to the mean of its points, and repeat until
nothing significant changes.

- [Presentation (13 slides)](k-means/kmeans_clustering_presentation.pptx)
- [Narration script (about 10 minutes)](k-means/speaker_notes.txt)

It covers clustering, the algorithm steps, Euclidean distance, a solved numerical example, WCSS, the Elbow
Method, applications and exam questions.

## Other lectures

| Topic | File |
|---|---|
| Unsupervised Learning (12 slides) | [PowerPoint](unsupervised-learning/Unsupervised_Learning.pptx) |
| Naive Bayes Algorithm (13 pages) | [PDF](naive-bayes/Naive_Bayes_Algorithm.pdf) |
| Support Vector Machine (8 pages) | [PDF](support-vector-machine/SVM_Explained_Simply.pdf) |

## Fonts and rebuilding the K-Means deck

The K-Means deck uses [Poppins](https://fonts.google.com/specimen/Poppins) and
[Inter](https://fonts.google.com/specimen/Inter). Install them before presenting, or the text may shift.

To rebuild it, put `Poppins-Regular.ttf`, `Poppins-Bold.ttf`, `Inter-Regular.ttf` and `Inter-Bold.ttf` in
`k-means/assets/fonts/`, then:

```bash
cd k-means
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python make_assets.py && .venv/bin/python build_presentation.py
```
