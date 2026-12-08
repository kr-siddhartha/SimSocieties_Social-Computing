# Recover the confirmation after a CPU-only GPU failure

The confirmation stopped because the saved Ollama runtime reported zero GPU memory for Llama. NVIDIA also reported that the GPU was lost and recommended a system restart. These observations identify device availability failure, but do not establish why it occurred.

The affected confirmation is:
results/confirmation_20261113T140959_d6d14a80

At preparation of these helpers it had zero accepted decisions. The CPU-generated reply was rejected before scoring.

## What to do now

1. Save your work and **restart Windows**. Sleep is not a restart.
2. Open Ollama.
3. In this v2 folder, double-click **12_resume_after_gpu_recovery.cmd**.

The helper first checks NVIDIA and then sends one explicitly technical GPU-readiness probe to the original Llama model. That probe is saved under diagnostics and is never a personality observation. It must show positive GPU residency under the recorded settings.

If the check passes, the helper preserves the rejected CPU-only reply in full, with its request, metadata and a SHA256 audit receipt under the EXISTING run's recovery folder. It then removes only that uncommitted CPU response from the reusable cache, so the unchanged runner can retry the same scheduled question with the same seed.

The same confirmation then continues. Model versions, prompts, settings, scoring, schedule, frozen protocol and accepted decisions remain unchanged. The CPU-only technical attempt remains disclosed and excluded; no reply is selected based on the answer it contains.

**Do not rerun script 6 or create a replacement confirmation using script 7.** The existing attempt has already reserved these evaluation cases. Script 12 resumes it rather than bypassing that protection.

## The two new launchers

- **11_check_gpu.cmd:** check NVIDIA and perform a technical Llama GPU-readiness probe only. No personality questions are collected. This can leave Llama loaded for the normal keep-alive period.
- **12_resume_after_gpu_recovery.cmd:** check the GPU, preserve the inadmissible cached CPU attempt, and resume the latest stopped CPU-only v2 run. The latest such run is currently the confirmation above.

Both helpers stop if GPU readiness cannot be verified. They do not reboot, install a driver, change system power settings, or silently permit CPU-only data.

For a specific target, from PowerShell in this folder:
~~~powershell
python gpu_recovery.py recover --run-dir "FULL PATH TO THE EXISTING RUN FOLDER"
~~~

If recovery already archived the bad CPU reply but was interrupted before resuming, use the ordinary script 08 on the same run. No accepted decisions need deletion.

## Why ordinary resume alone did not solve this case

The runner intentionally reuses a saved response after an interruption to avoid collecting a new answer for the same question. Here that saved response fails the GPU requirement permanently: its recorded GPU memory is zero even if the PC has since recovered.

The sidecar handles only that infrastructure exception. It refuses to alter a committed decision or discard a GPU-eligible reply. Every excluded technical response is preserved with a reason and hash. It does not edit any of the frozen source/config files.

If GPU loss recurs after restarting, stop and investigate the NVIDIA/Windows device problem. Repeatedly creating new study attempts is not a fix. The precise driver, power or hardware cause has not been established here.

## Verification

Recovery tests use temporary fake GPU/model states. They cover healthy/lost driver reports, GPU-unavailable probes, preservation of frozen evidence, refusal to change accepted/GPU-eligible replies, request/seed mismatches, source/protocol changes, active-run protection and same-run resume.

No real confirmation questions were retried while the GPU was unavailable. Existing development results and all original confirmation evidence remain preserved.


## Windows sleep/wake evidence

The Windows System log records entry into sleep around 7:32 PM IST on 13 November 2026 and return from low power around 7:36 PM IST. The confirmation then reported CPU-only execution around 7:40 PM IST, and NVIDIA reported GPU lost. This sequence suggests a sleep/wake-related GPU recovery problem; it does not establish the precise driver, power or hardware cause. Keep the PC awake between study runs as well as during collection.
