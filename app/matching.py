import hashlib
import os
from rapidfuzz import fuzz
from opensearchpy import OpenSearch, exceptions

OPENSEARCH_URL = os.getenv("OPENSEARCH_URL", "http://opensearch:9200")
INDEX = os.getenv("OPENSEARCH_INDEX", "findings")

# Initialize OpenSearch client
os_client = OpenSearch([OPENSEARCH_URL])


def content_hash(text: str):
    """Return a SHA256 hash of normalized text."""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def fuzzy_score(new_text, existing_text):
    """Compute similarity between two strings using fuzzy matching."""
    return max(
        fuzz.token_sort_ratio(new_text, existing_text),
        fuzz.partial_ratio(new_text, existing_text),
    )


def ensure_index_exists():
    """Automatically create the OpenSearch index if missing."""
    try:
        if not os_client.indices.exists(index=INDEX):
            print(f"[ℹ️] OpenSearch index '{INDEX}' not found. Creating it...")
            mapping = {
                "settings": {
                    "index": {"number_of_shards": 1, "number_of_replicas": 0}
                },
                "mappings": {
                    "properties": {
                        "id": {"type": "keyword"},
                        "client_id": {"type": "keyword"},
                        "source": {"type": "keyword"},
                        "title": {"type": "text"},
                        "content": {"type": "text"},
                        "score": {"type": "float"},
                        "created_at": {"type": "date"},
                    }
                },
            }
            os_client.indices.create(index=INDEX, body=mapping)
            print(f"[✅] OpenSearch index '{INDEX}' created successfully.")
    except exceptions.ConnectionError:
        print("[❌] Could not connect to OpenSearch. Is the service running?")
    except Exception as e:
        print(f"[⚠️] Failed to ensure index exists: {e}")


def index_to_opensearch(finding_dict):
    """Index a new finding document into OpenSearch."""
    ensure_index_exists()
    try:
        os_client.index(index=INDEX, body=finding_dict, id=finding_dict["id"], refresh=True)
        print(f"[✅] Indexed finding {finding_dict['id']} into OpenSearch.")
    except Exception as e:
        print("OpenSearch index error:", e)


def search_similar(text, top_k=5):
    """Perform fuzzy search for similar content."""
    q = {
        "size": top_k,
        "query": {"match": {"content": {"query": text, "fuzziness": "AUTO"}}},
    }
    try:
        res = os_client.search(index=INDEX, body=q)
        results = [
            {"id": hit["_id"], "score": hit["_score"], "source": hit["_source"]}
            for hit in res.get("hits", {}).get("hits", [])
        ]
        return results
    except Exception as e:
        print("OpenSearch search error:", e)
        return []
