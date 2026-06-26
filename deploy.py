import os, json, urllib.request, zipfile, io, hashlib

# Read token from .env file
env_path = os.path.join(os.path.dirname(__file__), '.env')
with open(env_path) as f:
    env_content = f.read()

token = None
for line in env_content.strip().split('\n'):
    if line.startswith('CLOUDFLARE_API_TOKEN='):
        token = line.split('=', 1)[1].strip()
        break

if not token:
    print('No token found')
    exit(1)

account_id = '8b66c39668cbc6de386b6112aec65b07'
project_name = 'tinyspark'

# Build manifest: key = path, value = hash
dist_dir = os.path.join(os.path.dirname(__file__), 'dist')
manifest = {}
for root, dirs, files in os.walk(dist_dir):
    for f in files:
        fp = os.path.join(root, f)
        arcname = '/' + os.path.relpath(fp, dist_dir).replace(os.sep, '/')
        with open(fp, 'rb') as fh:
            file_hash = hashlib.sha256(fh.read()).hexdigest()
        manifest[arcname] = file_hash

print(f'Manifest entries: {len(manifest)}')

# Create deployment
url = f'https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects/{project_name}/deployments'
payload = json.dumps({'manifest': manifest}).encode()
req = urllib.request.Request(url, data=payload, method='POST')
req.add_header('Authorization', f'Bearer {token}')
req.add_header('Content-Type', 'application/json')

try:
    resp = urllib.request.urlopen(req)
    data = json.loads(resp.read())
    deployment_id = data['result']['id']
    deploy_url = data['result']['url']
    print(f'Deployment: {deployment_id}')
    print(f'URL: {deploy_url}')
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print(f'Error {e.code}: {body}')
    exit(1)
