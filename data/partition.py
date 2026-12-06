import numpy as np


def dirichlet_partition(labels, n_clients, alpha, seed=42, min_size=10):
    """Split sample indices across clients. Small alpha = more skewed (non-IID)."""
    labels = np.asarray(labels)
    rng = np.random.default_rng(seed)
    while True:
        idx_per_client = [[] for _ in range(n_clients)]
        for c in np.unique(labels):
            idx = np.where(labels == c)[0]
            rng.shuffle(idx)
            props = rng.dirichlet([alpha] * n_clients)
            cuts = (np.cumsum(props) * len(idx)).astype(int)[:-1]
            for client, part in enumerate(np.split(idx, cuts)):
                idx_per_client[client].extend(part.tolist())
        if min(len(p) for p in idx_per_client) >= min_size:
            return [np.array(p) for p in idx_per_client]
