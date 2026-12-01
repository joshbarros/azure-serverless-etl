import json
import os
import urllib.request

import azure.functions as func
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp()


@app.route(route="ingest", auth_level=func.AuthLevel.ANONYMOUS)
def ingest(req):
    rows = []
    for page in range(1, 4):
        url = f"https://api.github.com/users/joshbarros/repos?per_page=100&page={page}&sort=updated"
        r = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "azure-fn"})
        with urllib.request.urlopen(r, timeout=20) as resp:
            batch = json.load(resp)
        if not batch:
            break
        rows += batch
        if len(batch) < 100:
            break

    payload = json.dumps([
        {"full_name": x.get("full_name"), "language": x.get("language"),
         "stars": x.get("stargazers_count"), "pushed_at": x.get("pushed_at")}
        for x in rows
    ])

    conn = os.environ.get("AZURE_STORAGE_CONNECTION_STRING") or os.environ["AzureWebJobsStorage"]
    container = os.environ.get("CONTAINER", "repos")
    svc = BlobServiceClient.from_connection_string(conn)
    svc.get_container_client(container).upload_blob(name="github_ingest.json", data=payload, overwrite=True)

    return func.HttpResponse(f"ingested {len(rows)} repos -> blob {container}/github_ingest.json", status_code=200)
