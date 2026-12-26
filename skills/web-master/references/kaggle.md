> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

# Kaggle: free extra compute (optional)

## Contents

1. When to offer it
2. What the person gets
3. Set up once
4. Run a job
5. Hand the result back
6. Rules

## 1. When to offer it

Offer Kaggle once when a job is too big for the current environment: long or 1080p video, voice-over, batches of images, or heavy test runs. If the person says no or has no account, carry on locally at the measured level and do not bring it up again.

Be accurate: code-made video is drawn by a browser, so it mainly uses CPU. A GPU helps only work that is written for a GPU, such as running an image model. Leave `--gpu` off for scenes and voice-over.

## 2. What the person gets

Figures from third-party guides, read in December 2026; confirm on Kaggle before promising: about 4 CPU cores and 30 GB RAM, sessions up to 12 hours, two T4 GPUs with about 30 GPU hours a week, and a separate TPU allowance. Notebooks are free. Internet access and GPUs need a phone-verified account.

## 3. Set up once

1. Create an account at https://www.kaggle.com and verify the phone number in Settings.
2. Preferred: add the official connector. In Claude, open the connectors settings, add a custom connector with the name Kaggle and the address `https://www.kaggle.com/mcp`, then sign in. Connector availability depends on the plan and organisation.
3. Fallback when there is no connector but code can run: install the Kaggle command line tool and create an API token in Kaggle Settings. The person stores it as the `KAGGLE_API_TOKEN` environment variable on their own machine. Never ask them to paste a token into the chat or a file.

## 4. Run a job

Build the job, from the project folder:

```
python3 <web-master folder>/scripts/kaggle_job.py --user NAME --title hero-video --scene scene.html --duration 12 --voice narration.txt
```

- With the connector: create a private script notebook with internet on, using the content of `kaggle-job/job.py` (tool `save_notebook`), check it with `get_notebook_session_status`, and fetch results with `download_notebook_output`. Tool names can change; use the ones the connector lists.
- With the command line: `kaggle kernels push -p kaggle-job`, then `kaggle kernels status NAME/hero-video`, then `kaggle kernels output NAME/hero-video -p kaggle-out`.
- With neither: give the person `job.py`, ask them to make a new notebook, paste it, turn internet on and choose Save Version.

Long videos are rendered in parts inside the job (see `references/batching.md`).

The scene must be self-contained (fonts and images embedded), because only the HTML file travels. For footage or large assets, the person uploads them as a private Kaggle Dataset.

Voice-over uses Kokoro-82M (Apache-licensed weights, `af_heart` voice by default). Match the script to the video length, about two to three words per second, then listen once and add WebVTT captions.

## 5. Hand the result back

Always give all of these:

1. The results link: `https://www.kaggle.com/code/NAME/TITLE`, Output tab.
2. The exact file to download, for example `video-voice.mp4`.
3. The exact place and name in the project, for example `public/media/hero.mp4`.
4. The code that already points at that path, so the file works as soon as it is added.

Check the file before calling it done with `../wm-video-on-the-web/scripts/video_audit.py`.

## 6. Rules

- One Kaggle account per person, and follow Kaggle's terms; if a use is not allowed there, render elsewhere.
- Keep notebooks private unless the person asks. Upload nothing secret or personal.
- Say what was really run. A job that was only prepared is not a finished video.
