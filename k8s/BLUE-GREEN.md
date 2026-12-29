# Manual blue-green deployment

The public Service stays named `k8s-deployment-public`. It sends traffic to the
Deployment selected by its `app` label:

- `k8s-deployment` is blue.
- `k8s-deployment-green` is green.

The initial green manifest uses the image digest that is currently running.
Keep the current public Service selector unchanged until a new candidate passes
its health check.

## Deploy a candidate

Use the immutable `sha-<commit>` image tag published by GitHub Actions. Check
which color is active:

```powershell
kubectl --kubeconfig k8s/akey-kubeconfig.yaml get service k8s-deployment-public `
  -n default -o jsonpath='{.spec.selector.app}'
```

Update the inactive Deployment. If blue is active, update green:

```powershell
kubectl --kubeconfig k8s/akey-kubeconfig.yaml set image deployment/k8s-deployment-green `
  app=ghcr.io/aleksandrbagdasarov/k8s-deployment:sha-<commit>
kubectl --kubeconfig k8s/akey-kubeconfig.yaml rollout status deployment/k8s-deployment-green `
  -n default --timeout=180s
```

If green is active, use `deployment/k8s-deployment` instead.

Test the candidate before switching traffic. Keep this command running, then
request `http://127.0.0.1:18000/health` in another terminal. Use the inactive
Deployment's name in the command:

```powershell
kubectl --kubeconfig k8s/akey-kubeconfig.yaml port-forward `
  deployment/k8s-deployment-green 18000:8000 -n default
```

## Switch traffic

After the candidate passes its health check, change the public Service selector.
Use `k8s-deployment-green` to activate green or `k8s-deployment` to activate
blue:

```powershell
kubectl --kubeconfig k8s/akey-kubeconfig.yaml patch service k8s-deployment-public `
  -n default --type merge `
  -p '{"spec":{"selector":{"app":"k8s-deployment-green"}}}'
```

The public endpoint remains
`http://akey-services-bsxxy.kubernetes.ubicloud.app`. To roll back, patch the
selector to the previous color's `app` label.

Keep the previous Deployment running until the new version is verified. For the
next release, update the inactive color, test it, and switch the selector again.
