from .schemas import Cluster

def rank_clusters(clusters: list[Cluster]) -> list[Cluster]:
    return sorted(clusters, key=lambda c: (-c.priority_score, -c.count))
