$ErrorActionPreference = "Stop"

$tag = (git rev-parse --short=12 HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or -not $tag) {
    throw "Create a Git commit before you deploy."
}

$changes = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $changes) {
    throw "Commit all changes before you deploy."
}

docker build -t "fastapi-health:$tag" -f Dockerfile .
if ($LASTEXITCODE -ne 0) {
    throw "Docker image build failed."
}

$manifest = Get-Content "k8s/deployment.yaml" -Raw
$manifest = $manifest.Replace(
    "fastapi-health:COMMIT_SHA",
    "fastapi-health:$tag"
)
$manifest | kubectl apply -f -
if ($LASTEXITCODE -ne 0) {
    throw "Kubernetes apply failed."
}

kubectl rollout status deployment/fastapi-health
if ($LASTEXITCODE -ne 0) {
    throw "Kubernetes rollout failed."
}
