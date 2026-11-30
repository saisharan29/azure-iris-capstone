import json
import os
from functools import lru_cache

from azure.core import MatchConditions
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
from azure.cosmos import CosmosClient
from azure.data.tables import TableServiceClient, UpdateMode
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient, ContentSettings
from azure.storage.queue import QueueClient, TextBase64EncodePolicy


class AzureStore:
    def __init__(self):
        credential = DefaultAzureCredential()
        self.blobs = BlobServiceClient(os.environ["BLOB_ENDPOINT"], credential=credential)
        self.queue = QueueClient(os.environ["QUEUE_ENDPOINT"], "inference-requests", credential=credential,
                                 message_encode_policy=TextBase64EncodePolicy())
        self.backend = os.getenv("METADATA_BACKEND", "cosmos")
        if self.backend == "table":
            self.table = TableServiceClient(os.environ["TABLE_ENDPOINT"], credential).get_table_client("inferences")
        else:
            self.cosmos = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential)
            self.container = self.cosmos.get_database_client("pipeline").get_container_client("inferences")

    def read_input(self, name, etag):
        return self.blobs.get_blob_client("input", name).download_blob(
            etag=etag, match_condition=MatchConditions.IfNotModified, max_concurrency=1).readall()

    def read_result(self, key):
        try:
            return json.loads(self.blobs.get_blob_client("output", key + ".json").download_blob().readall())
        except ResourceNotFoundError:
            return None

    def write_result_once(self, key, result):
        try:
            self.blobs.get_blob_client("output", key + ".json").upload_blob(
                json.dumps(result), overwrite=False, content_settings=ContentSettings(content_type="application/json"))
            return result
        except ResourceExistsError:
            return self.read_result(key)

    def upsert(self, result):
        if self.backend == "table":
            # Reverse UTC timestamp sorts recent entries first; one partition is sufficient for this small lab.
            ticks = int(__import__("datetime").datetime.fromisoformat(result["timestamp"]).timestamp() * 1_000_000)
            row = f"{9999999999999999 - ticks:016d}-{result['id']}"
            self.table.upsert_entity({"PartitionKey": "inferences", "RowKey": row, **result}, mode=UpdateMode.REPLACE)
        else:
            self.container.upsert_item(result)

    def recent(self):
        if self.backend == "table":
            import itertools
            rows = list(itertools.islice(self.table.query_entities("PartitionKey eq 'inferences'", results_per_page=20), 20))
        else:
            rows = list(self.container.query_items("SELECT TOP 20 * FROM c ORDER BY c.timestamp DESC", enable_cross_partition_query=True))
        fields = ("id", "timestamp", "fileName", "prediction", "confidence", "modelVersion", "durationMs")
        return [{k: row[k] for k in fields} for row in rows]


@lru_cache(maxsize=1)
def get_store():
    return AzureStore()
