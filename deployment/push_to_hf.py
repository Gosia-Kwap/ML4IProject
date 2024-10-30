from huggingface_hub import HfApi
import os

hf_api = HfApi()
#hf_token = os.getenv("HF_TOKEN")  # Load the token from the environment variable
hf_token = 'insert you token'
# generate local path root
path = os.path.join(os.getcwd(), 'deployment')

# Specify the file(s) you want to upload
files_to_upload = [
    {
        "local_path": os.path.join(path, "merged.csv"),  # Local path
        "repo_path": "data/merged.csv"  # Path in HF
    },
    {
        "local_path": os.path.join(path,"outliers_NO2.csv"),
        "repo_path": "data/outliers_NO2.csv"
    },
    {
        "local_path": os.path.join(path,"outliers_O3.csv"),
        "repo_path": "data/outliers_O3.csv"
    },
    {
        "local_path": os.path.join(path,"predictions_NO2.csv"),
        "repo_path": "data/predictions_NO2.csv"
    },
    {
        "local_path": os.path.join(path,"predictions_O3.csv"),
        "repo_path": "data/predictions_O3.csv"
    },
    {
        "local_path": os.path.join(path, "metrics_results_NO2.csv"),
        "repo_path": "data/metrics_results_NO2.csv"
    },
    {
        "local_path": os.path.join(path,"metrics_results_O3.csv"),
        "repo_path": "data/metrics_results_O3.csv"
    }
]

# Specify repo_id
repo_id = "Juliabelloni/weather-forecasting"
if hf_token == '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':
    print('Token works')
else:
    print('Token does not work')

# Upload each file
for file in files_to_upload:
    print(f"Uploading to space with token {hf_token}...")

    hf_api.upload_file(
        path_or_fileobj=file["local_path"],  # Local file path
        path_in_repo=file["repo_path"],  # Destination path in the HF repo
        repo_id=repo_id,
        token=hf_token,
        repo_type="space"
    )
