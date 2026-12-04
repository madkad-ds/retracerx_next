# ReTraceRx — Conversation record: A0 (environment, repo and Neo4j container)

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A0 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**One file.** This chat is small enough that the record, and its word-for-word evidence
(Appendices C, D, E), fit in a single project doc. Section numbers match the other conversation
records.

**Rules this record follows** (agreed with the project owner, 2026-11-17):

- **An image of the chat, as it happened.** Content is reproduced as the chat left it. Items that
  are stale, or that a later conversation fixed or contradicted, are left as they stood.
- **Later information is kept apart and labelled.** It appears only under a "later status" heading
  or in §12.3 — never mixed into the account of the chat.
- **The documenter's own observations are kept and tagged [I].**
- **Scripts and config files are not reprinted** (the repository is their source); **files that are
  more decision than code are.** This chat wrote neither: it produced commands and two short
  hand-off texts, which exist only in the chat and are therefore reproduced here.

**Amended at the index (2026-11-19).** Two statements of the documenter's were corrected: the
later-status cell of decision A0-7 in §7 and the fifth note of §10.3. The earlier wording stands
beside each in parentheses. See entry AM6 of the register of amendments in the project index
(`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this file was changed.

---

## 0. Reading guide

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — output the user pasted, or text written in the chat. |
| **[I]** | The documenter's own inference or observation. Not stated in the chat. |
| **[U]** | Not recoverable from the transcript. |

| term | meaning |
|---|---|
| EC2 / instance / "the box" | Amazon's rented virtual machines; here one `g6e.xlarge` GPU machine. |
| AMI | Amazon Machine Image — the operating-system image the instance was launched from. |
| security group | AWS's per-instance firewall. |
| Elastic IP | A fixed public address that survives stopping and starting the instance. |
| EBS | The instance's disk; it persists when the instance is stopped. |
| SSH config / `Host` block | A named shortcut in `~/.ssh/config` so `ssh retracerx` carries all connection settings. |
| `LocalForward` / tunnel | An SSH setting that makes a port on the laptop behave as a port on the box. |
| Docker / image / container / volume | Software packaging: an *image* is the template, a *container* a running copy, a *volume* (here a bind mount) a host folder mapped into it. |
| Neo4j / bolt / Cypher | The graph database / its query protocol (port 7687; the browser UI is on 7474) / its query language. |
| `uv` / venv | A fast Python package manager / an isolated Python environment (`.venv-data`). |
| PAT | Personal Access Token — a GitHub credential used in place of a password. |
| GCM | Git Credential Manager — stores Git credentials on the laptop. |
| OptimusKG | The biomedical knowledge graph the project loads from A1 onward. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "Retracerx - Data Foundations - A0" |
| Link | https://claude.ai/chat/1c7df46c-4b71-4813-8400-6b4665869de9 |
| Chat last updated | 2026-07-22 13:14 UTC **[V]** |
| Work on the box | 2026-07-14 **[V]** (Neo4j start-up log stamped `2026-07-14 11:54` UTC) |
| Size | 44 turns (22 user, 22 assistant), numbered 0–43. Read end to end. |
| Stage | Phase A (Data Foundations), step **A0** — environment bootstrap: SSH access, Docker, the repo, the Python environment, the Neo4j container. |
| Depends on | An EC2 `g6e.xlarge` already launched by the user; a Git repo already pushed to a remote; the Phase A how-to (v1). |
| Feeds | **A1** (the hand-off text at turn 43 is what opens the A1 chat) and every later step: all of them run in this environment. |

---

## 2. Outcome in brief

- SSH access by `ssh retracerx` with the Neo4j ports tunnelled; the user is `ec2-user`, not `ubuntu`.
- The user's public repo cloned onto the box; all work runs from the repo root.
- Python environment `.venv-data` on Python **3.12.13** with 78 packages installed, after the first
  attempt failed on the system's Python 3.9.
- Neo4j **5.26.28** running in container `retracerx-neo4j`, reached from the laptop's browser
  through the tunnel.
- Four small failures were hit and fixed (wrong SSH user, a missing `uv` env file, Python too old,
  `git add` blocked by a container-owned folder).
- Left at the end: container stopped, instance stopped, no Elastic IP, no files written by the
  chat. Next step named: A1.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `ReTraceRx_PhaseA_Data_Foundations_HowTo.md` (upload; the original how-to) | **[U]** Content not stored. The project holds a later version of it (`ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md`, with A1's errata merged). |
| 0 | Facts stated by the user: "a little bit of familiarity" with EC2; a `g6e.xlarge` already launched; wants to SSH "using config" | **[V]** |

### 3.2 The user's 22 messages

Instruction messages word for word; terminal output is in Appendix C.

| turn | message |
|---|---|
| 0 | "User has a little bit of familiarity about working with a AWS EC2.  They have launched a g6e.xlarge instance which they will look to ssh using config.  Provide step by step instructions including any code/scripts required for A0, including any changes to ssh config" |
| 2 | SSH host-key prompt followed by `Permission denied (publickey…)` (App. C1) |
| 4 | "it was the username.  user had tried ubuntu - Amazon OSS AMI GPU os was used.  Only for logging." |
| 6 | "for logging: docker is pre-installed. Docker version 25.0.14, build 0bab007" |
| 8 | `uv` installer output, then `source $HOME/.local/bin/env` failing (App. C2) |
| 10 | "Before step 4, user has a git repo initiated in their local and pushed to remote.  provide steps to fork(?) the repo to the EC2 and then do step 4?" |
| 12 | "Instead of github ssh user has credential manager for git" |
| 14 | "it was a public personal repo and cloned without creds" |
| 16 | "if user needs to pull a branch and push changes?" |
| 18 | `uv pip install …` failing on Python 3.9.25 (App. C3) |
| 20 | "Just to log, no response required:" + the successful install log, 78 packages (App. C4) |
| 22 | "any changes required here, since the move to cloned repo?" + the `mkdir`/`docker run` command pasted as one run-on line |
| 24 | `docker logs -f retracerx-neo4j` output (App. C5) |
| 26 | "connected on local to bolt using login creds and using localhost 7474" |
| 28 | "ok, where do I run the cypher query? \"$: welcome\" ? Also, if I want to stop instance now and get to A1 later what would I need to do?" |
| 30 | "how to do docker stop in the same window/tab as the running docker?" |
| 32 | "ctrl + c or command + c?" |
| 34 | `docker stop` output followed by `channel N: open failed` lines (App. C6) |
| 36 | `git add .` warning: permission denied on `neo4j/import/` (App. C7) |
| 38 | "how to allocate an Elastic IP and associate it with the instance" |
| 40 | "Provide a set of bullet point reminders when new session for A1 starts" |
| 42 | "give a brief bullet point list of all A0 steps accomplished so far, for someone to start working on A1." |

---

## 4. Turn log

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A0 instructions incl. SSH config | Six steps: SSH config with port forwards, connect, Docker + `uv`, project + Python env, Neo4j container, verify. Assumed user `ubuntu`. Offered to bundle steps 3–5 into `a0_setup.sh`. | §10 |
| 2–3 | SSH `Permission denied (publickey)` | Diagnosis: reached the server, so network is fine; most likely wrong username, else wrong key. Test with `ssh -o User=ec2-user retracerx`. | §8 P1 |
| 4–5 | It was the username | `User ec2-user` in the config. Note on installing Docker the Amazon Linux way if needed. | §7 |
| 6–7 | Docker 25.0.14 pre-installed | Skip install; enable the daemon, add user to the `docker` group, test with `hello-world`. | §10 |
| 8–9 | `uv` installed; `env` file missing | `export PATH="$HOME/.local/bin:$PATH"`; optionally add it to `~/.bashrc`. | §8 P2 |
| 10–11 | "fork(?)" the repo onto the box | It is a *clone*, not a fork. Two auth options (SSH agent forwarding; HTTPS + PAT). Run step 4 inside the repo. `.gitignore` entries. | §7 |
| 12–13 | User has Git Credential Manager, not GitHub SSH | GCM does not follow to the box; use a fine-grained PAT over HTTPS; `cache` helper preferred over `store`. | §7 |
| 14–15 | Repo is public; cloned without credentials | No auth needed for read. Reminder: public repo, so commit nothing sensitive or non-redistributable. | §7 |
| 16–17 | Pull a branch and push changes | Branch, commit and push commands; pushing needs a PAT with write access; set Git identity; check `git status` first. | App. D2 |
| 18–19 | Install fails: Python 3.9.25 | Recreate the venv with `uv venv .venv-data --python 3.12`; suggested committing `.python-version`. | §8 P3 |
| 20–21 | Install log (logging only) | Acknowledged: 78 packages on Python 3.12.13. | §6 |
| 22–23 | Any change to the Neo4j command after the move to the repo? | None — it is `$PWD`-relative; run from the repo root. Run `mkdir` separately (the paste had collapsed onto one line). Ignore `neo4j/data/` in Git. | §10 |
| 24–25 | Neo4j start-up log | Healthy start. Ownership warning benign. `NEO4J_AUTH` only applies on an empty data volume. | §6, §8 |
| 26–27 | Browser connected through the tunnel | A0 declared closed. Optional: create the A3 constraint and index now. Preview of A1 (pin the DOI first). | §9 |
| 28–29 | Where to run Cypher; how to stop until later | Browser command bar. Stop vs terminate; stop the container first; address changes on restart; restart commands; Elastic IP suggested. | §10.4 |
| 30–31 | Stop Docker in the window showing logs | Ctrl+C ends the log follow, not the container; then `docker stop`. | §8 |
| 32–33 | Ctrl+C or Command+C | Ctrl+C, also on a Mac. | §8 |
| 34–35 | `channel N: open failed` after stopping | Harmless — a browser tab still polling the tunnel. `exit`, then stop the instance. | §8 |
| 36–37 | `git add .` permission denied | The container owns `neo4j/import/` and `neo4j/data/`; ignore both in Git. Do not `chown` them back. | §8 P4 |
| 38–39 | How to allocate an Elastic IP | Console and CLI steps; corrected its own earlier cost statement after a web search. | App. D3, §8 |
| 40–41 | Reminders for the A1 session | Nine-bullet restart checklist. | App. E1 |
| 42–43 | Summary of A0 for whoever starts A1 | Ten-bullet hand-off plus three notes. | App. E2 |

---

## 5. Deliverables

**No files were written in this chat** — no scripts, no config files, no decision files, no
documents. Everything was delivered as commands in the replies and run by the user.

| what the chat produced | turn | where it is recorded here |
|---|---|---|
| SSH config block (final form, `User ec2-user`) | 1, 5 | §10.2 |
| Setup commands (Docker, `uv`, clone, venv, install, Neo4j container, verify) | 1–25 | §10.2 |
| `.gitignore` entries: `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/` | 11, 37 | §10.2 |
| Git branch / push workflow and credential options | 11, 13, 17 | App. D1–D2 |
| Shutdown and restart procedure | 29, 35 | §10.4 |
| Elastic IP procedure | 39 | App. D3 |
| Restart checklist for A1 | 41 | App. E1, verbatim |
| A0 hand-off summary | 43 | App. E2, verbatim |

Offered but not produced: an `a0_setup.sh` bundling steps 3–5 (turn 1; the user did not take it up).

Suggested, with no sign in the transcript of whether it was done **[U]**: adding the PATH line to
`~/.bashrc` (turn 9); committing a `.python-version` file containing `3.12` (turn 19); setting the
Git identity on the box (turn 17); creating a PAT for pushing (turns 13, 17).

---

## 6. Measured results

All **[V]**, from the user's pasted output.

| measure | value | turn |
|---|---|---|
| Default user on the AMI | `ec2-user` ("Amazon OSS AMI GPU os", in the user's words) | 4 |
| Docker | `Docker version 25.0.14, build 0bab007`, pre-installed | 6 |
| `uv` | 0.11.28, installed to `/home/ec2-user/.local/bin` (`uv`, `uvx`) | 8 |
| System Python | 3.9.25 — too old for `optimuskg` (needs ≥ 3.12) | 18 |
| venv Python | 3.12.13 | 20 |
| Install | 78 packages — resolved in 420 ms, prepared in 17.04 s, installed in 34.75 s | 20 |
| Key versions | `optimuskg==1.0.0` · `polars==1.42.1` · `pyarrow==25.0.0` · `rdkit==2026.3.3` · `duckdb==1.5.4` · `neo4j==6.2.0` · `pykeen==1.11.1` · `torch==2.13.0` (CUDA 13 wheels) · `requests==2.34.2` · `numpy==2.5.1` · `pandas==3.0.3` · `scipy==1.18.0` — full list in App. C4 | 20 |
| Neo4j | 5.26.28 (image `neo4j:5-community`); `Started.` at 2026-07-14 11:54:43 UTC; bolt on 7687, HTTP on 7474 | 24 |
| Browser over the tunnel | connected to bolt with the login credentials via `localhost:7474` | 26 |
| Non-sudo Docker | works — **[I]** the user ran `docker stop` without `sudo` at turn 34 | 34 |
| Prompt on the box | `(.venv-data) [ec2-user@ip- retracerx]$` — the repo directory is named `retracerx` | 34 |

---

## 7. Decisions

"Later status" is taken from `RETRACERX_PHASE_A_STATUS_COMPLETED.md`,
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` and the A3 conversation record — not from this chat.

| # | decision | rationale | alternatives | decided by | later status |
|---|---|---|---|---|---|
| A0-1 | Reach the box by a named SSH host with `LocalForward` on 7474 and 7687; keep those ports **closed** in the security group (only 22 open) | Neo4j is used from the laptop without exposing it to the internet. | Opening the ports publicly. | Assistant, turn 1; followed by the user. | Stands. |
| A0-2 | SSH user `ec2-user` | The AMI is Amazon Linux, not Ubuntu. | `ubuntu` (assumed at turn 1; failed). | Found by the user, turn 4. | Stands. |
| A0-3 | Work inside a **clone of the user's existing repo**, from its root | The user already had a repo on a remote. | A fresh `~/retracerx` directory (turn 1's plan). | User, turn 10. | Stands. |
| A0-4 | Read access needs no credential (public repo over HTTPS). Pushing from the box will need a PAT with *Contents: Write*; prefer the in-memory `cache` credential helper over `store`. | GCM stays on the laptop; `store` writes the token to disk in plain text. | SSH agent forwarding (needs a GitHub SSH key, which the user does not use). | Assistant's recommendation, turns 13, 17. Not acted on in this chat. | Status doc: "Push requires a PAT (Contents: Write)". |
| A0-5 | Python 3.12 for the venv, fetched by `uv` (`uv venv .venv-data --python 3.12`) | `optimuskg` requires ≥ 3.12; leaves the system Python untouched. | Installing a newer system Python. | Assistant, turn 19, after the failure. | Stands (3.12.13). |
| A0-6 | Packages installed unpinned: `optimuskg polars pyarrow rdkit duckdb neo4j pykeen requests` | "The A0 install verbatim" from the how-to. | — | How-to / assistant, turn 1. | Status doc: versions "locked in `requirements-data.lock`". |
| A0-7 | Neo4j as a Docker container: image `neo4j:5-community`, auth `neo4j`/`retracerx`, heap 4G, page-cache 4G, volumes `<repo>/neo4j/data` and `<repo>/neo4j/import` | ~32 GB RAM makes 4G + 4G comfortable; mounts inside the repo so A3's CSVs land there. | — | Assistant, turn 1; unchanged at turn 23. | The settings stand, but this `docker run` line was superseded twice: the container was re-created at A8 to add the Graph Data Science plugin, and again in Phase B with a plugins folder bound from the host for the APOC jar (Phase B status doc: "A0's container is superseded"). Status doc: no restart policy was set (amended at the index, 2026-11-19, after the Phase B record, §8.5 #9, #10 and §12.3 R7 there; earlier wording: "Stands. Status doc: no restart policy was set."). |
| A0-8 | Git ignores `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/`; **`data/` is not ignored wholesale** | The venv is machine-specific; the `neo4j/` mounts are container-owned (and block `git add`); the how-to wants the frozen holdout under `data/` versioned. | `chown`-ing the folders back (rejected: the container re-takes them on next start). | Assistant, turns 11 and 37. | Status doc: `.gitignore` also covers `logs/`. |
| A0-9 | Do not create the A3 constraint and index early | Optional; A3 covers it. | Creating them on the empty database (offered at turn 27). | Not done — recorded at turn 43. | The offered constraint used `n.id_curie`; A2/A3 later established that property does not exist, so it would have enforced nothing. |
| A0-10 | Stop (never terminate) the instance when idle; stop the container first | Stop keeps the disk; terminate destroys it. A clean container stop flushes the store. | — | Assistant, turn 29. | Stands. A3 later added a longer grace period (`docker stop -t 120`). |
| A0-11 | Elastic IP: explained and recommended as a convenience; **not allocated** at the end of the chat | Avoids editing `HostName` after each restart, at a small continuous charge. | Updating `HostName` each time (what the hand-off records). | Left to the user. | Allocated later: status doc "Elastic IP allocated. `HostName` … is stable", superseding this chat's hand-off note. |
| A0-12 | Raise heap and page-cache to ~8G before the A3 bulk import (recreate the container then) | The how-to's warning about the ~20M-edge import. | — | Carried as a note for later, turns 1 and 43. | Never needed: the import runs offline with its own memory budget and peaked at 549 MiB; the container was not recreated for it. |

---

## 8. Problems and corrections

### 8.1 Failures hit (in order)

| # | turn | symptom | cause | fix |
|---|---|---|---|---|
| P1 | 2 | `ubuntu@…: Permission denied (publickey,gssapi-keyex,gssapi-with-mic).` | Wrong username: the AMI is Amazon Linux. Turn 1 had assumed an Ubuntu image. | `User ec2-user` in `~/.ssh/config`. |
| P2 | 8 | `bash: /home/ec2-user/.local/bin/env: No such file or directory` | The `uv` installer did not write the `env` file the instructions sourced. | `export PATH="$HOME/.local/bin:$PATH"` each session (or once in `~/.bashrc`). |
| P3 | 18 | `No solution found … current Python version (3.9.25) does not satisfy Python>=3.12 … all versions of optimuskg depend on Python>=3.12` | `uv venv` used the system Python 3.9. | Remove the venv; `uv venv .venv-data --python 3.12`; reinstall. |
| P4 | 36 | `warning: could not open directory 'neo4j/import/': Permission denied` on `git add .` | On first start the container took ownership of the mounted folders. | Add `neo4j/data/` and `neo4j/import/` to `.gitignore`. Do **not** `chown` them back. |

### 8.2 Statements the chat itself corrected

| turn | earlier statement | correction |
|---|---|---|
| 1 → 5 | "a g6e used for ML is almost certainly an Ubuntu-based Deep Learning AMI, so the user is `ubuntu`" | The image was Amazon Linux; user is `ec2-user`. |
| 10 → 11 | The user's "fork(?)" | Copying your own repo onto a machine is a *clone*. |
| 29 → 39 | An Elastic IP is charged "while the instance is stopped" | After a web search the assistant restated it: since 1 February 2024 AWS charges $0.005 per hour for every public IPv4 address, attached or idle (about $3.65 a month), so an Elastic IP bills continuously, and must be *released* — not just disassociated — to stop the charge. Figures are the chat's; not re-checked here. |

### 8.3 Small operational confusions

| turn | symptom | explanation |
|---|---|---|
| 22 | The `mkdir` and `docker run` commands pasted as one line with collapsed `\` continuations | Run `mkdir -p neo4j/data neo4j/import` on its own, then `docker run` as one block. |
| 24 | `Warning: Folder mounted to "/data" is not writable from inside container. Changing folder owner to neo4j.` | Benign on first run; it is also the origin of P4. |
| 24 | `Changed password … will only take effect if performed before the database is started for the first time` | Fine on a first start. `NEO4J_AUTH` sets the password only on an empty data volume. |
| 28 | Where does Cypher go? | The command bar at the top of the Neo4j Browser; `:`-prefixed entries (`:welcome`) are browser commands. |
| 30–32 | Cannot type while `docker logs -f` is running | **Ctrl+C** (also on a Mac) ends the log follow, not the container. |
| 34 | `channel 5: open failed: connect failed: Connection refused` after `docker stop` | An open browser tab still polling the tunnel. Close the tab. |

### 8.4 The documenter's observations **[I]**

| where | observation |
|---|---|
| Turns 11, 13, 15, 37 | The `.gitignore` snippet is given four times, each appending with `>>`; running more than one leaves duplicate lines (harmless). Only the turn-37 form lists all four entries. Turn 23 gives a guarded one-entry form (`grep -q … \|\| printf …`) that does not duplicate. |
| Turn 1 vs turn 9 | Turn 1's `source $HOME/.local/bin/env` is the line that fails in P2; the working line is turn 9's `export PATH=…`. |
| Turn 6 → 7 | No output of the `usermod` / `newgrp` / `hello-world` steps was pasted; that Docker works without `sudo` is shown only indirectly (§6). |
| Turns 27, 41 | The preview of A1 (`set_doi`, `load_graph(lcc=True)`, record `optimuskg.__version__`, "100+ releases") is how-to v1's plan, given before A1 was run. See the later-status note in §9. |
| Turn 43 | The hand-off says "no Elastic IP allocated" and "heap/page-cache raised to ~8G before the A3 bulk import"; both were later superseded (§7 A0-11, A0-12). |
| Dates | The container's first start is stamped 2026-07-14. The A3 chat's `docker ps` on 2026-07-23 shows it "Created 9 days ago" — consistent. |

---

## 9. Open and deferred items at the end of the chat

| item | state at end of chat | later status |
|---|---|---|
| A1 — acquire and pin OptimusKG | Next. The chat's preview: call `set_doi("doi:10.7910/DVN/IYNGEV")` before `load_graph(lcc=True)`; record `optimuskg.__version__`; the client "pulls latest by default" across "100+ releases". | A1 found that `set_doi` pins nothing, that `__version__` is the client's (stale) version, that two releases exist (1.0, 2.0), and froze the graph variant as `full`, not the LCC (how-to v2, A1 section). |
| Constraint `id_unique` / index `name_idx` | Not created. | A3 created a constraint on `(:Node).id` instead (§7 A0-9). |
| Elastic IP | Not allocated; `HostName` to be updated on each reconnect. | Allocated later. |
| Raise heap / page-cache before A3 | Carried forward as a to-do. | Not needed. |
| Pushing from the box | Needs a PAT; not set up in this chat. | The A1 chat ends with changes committed and pushed. |
| `git add .` at turn 36 | Mid-commit when the session moved on; whether it completed is **[U]**. | — |
| `a0_setup.sh` one-shot script | Offered, not requested. | Not in the status doc's script list. |
| `.python-version`, `~/.bashrc` PATH line | Suggested; **[U]** whether done. | Status doc still says to export PATH "every session". |

---

## 10. Re-run recipe — A0 on a fresh machine

The corrected path: every command below is from the chat, in the order that works, with the four
failures of §8.1 already avoided. Placeholders in capitals are the chat's own.

### 10.1 Before connecting

- An EC2 `g6e.xlarge` launched from the Amazon Linux GPU AMI; its key pair's `.pem` file on the
  laptop; the security group allowing inbound SSH (port 22) from your address. Ports 7474 and 7687
  stay closed.
- A Git repo already on a remote (public, in the original run).

### 10.2 Steps

**1 — laptop: key and SSH config** (turns 1, 5)

```bash
chmod 400 ~/.ssh/retracerx-key.pem
```

```
Host retracerx
    HostName ec2-XX-XX-XX-XX.compute-1.amazonaws.com
    User ec2-user
    IdentityFile ~/.ssh/retracerx-key.pem
    IdentitiesOnly yes
    ServerAliveInterval 60
    LocalForward 7474 localhost:7474
    LocalForward 7687 localhost:7687
```

`HostName` is the instance's Public IPv4 DNS from the EC2 console. Then `ssh retracerx`; everything
below runs on the box.

**2 — Docker** (turn 7; Docker 25.0.14 was pre-installed)

```bash
sudo systemctl enable --now docker      # start it + survive reboots (no-op if already running)
sudo usermod -aG docker $USER
newgrp docker                           # apply the group in this shell now
docker run --rm hello-world             # confirms non-sudo access works
```

**3 — `uv`** (turns 1, 9)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv --version                            # original run: uv 0.11.28
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc     # optional: make it stick
```

**4 — the repo** (turns 11, 13, 37)

```bash
git --version || sudo dnf install -y git
cd ~
git clone https://github.com/YOUR_USER/YOUR_REPO.git
cd ~/YOUR_REPO
printf 'neo4j/data/\nneo4j/import/\n.venv-data/\ndata/okg_cache/\n' >> .gitignore
```

Put the `.gitignore` entries in **before** the first `git add`. Do not ignore `data/` as a whole.

**5 — Python environment** (turns 19, 20)

```bash
uv venv .venv-data --python 3.12
source .venv-data/bin/activate
python --version                        # 3.12.x  (original run: 3.12.13)
uv pip install optimuskg polars pyarrow rdkit duckdb neo4j pykeen requests
echo "3.12" > .python-version           # optional: pins the version for the repo
```

Expected: `Resolved 78 packages … Installed 78 packages` (App. C4 has the exact versions).

**6 — Neo4j container, from the repo root** (turn 23)

```bash
cd ~/YOUR_REPO        # make sure you're at the repo root, not ~ or elsewhere
pwd                   # sanity check
mkdir -p neo4j/data neo4j/import
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  -v $PWD/neo4j/data:/data -v $PWD/neo4j/import:/var/lib/neo4j/import \
  neo4j:5-community
```

**7 — verify** (turns 23, 25)

```bash
docker ps
docker logs -f retracerx-neo4j     # wait for "Started."  (Ctrl-C to stop tailing)
docker exec -it retracerx-neo4j cypher-shell -u neo4j -p retracerx "RETURN 1 AS ok;"
```

Expected log: App. C5. Then, with the SSH session open, browse to `http://localhost:7474`, connect
to `bolt://localhost:7687`, log in `neo4j` / `retracerx`.

### 10.3 Later-status notes for a re-run

From later project documents, not from this chat:

- An Elastic IP was allocated afterwards, so `HostName` became stable (status doc §2).
- Do not raise heap or page-cache for the A3 import; it was never needed (status doc §2).
- The exact package versions were later locked in `requirements-data.lock` (status doc §2). The
  install command above is unpinned, so **[I]** a fresh machine today will resolve newer versions
  unless the lock file is used.
- Skip the optional `id_curie` constraint offered at turn 27 (§7 A0-9).
- A8 later had to recreate the container to add Neo4j's Graph Data Science plugin (status doc,
  failure A8-2), and Phase B recreated it again: its final `docker run` line binds a plugins
  folder from the host, holding an APOC jar of the server's own version, and no longer has the
  setting that fetched the Graph Data Science plugin at A8. **[I]** If the whole pipeline is being
  re-run, adding the Graph Data Science plugin when the container is first created avoids the
  first re-creation; whether one container can carry both plugins was not shown in any chat, so
  the two set-ups have to be used one after the other as in the original run, or tested together
  first — the project index's master re-run sequence sets this out (amended at the index,
  2026-11-19, after the Phase B record, §8.5 #9, #10, §9 #20 and §12.3 R7 there; earlier wording:
  "A8 later had to recreate the container to add Neo4j's Graph Data Science plugin (status doc,
  failure A8-2). **[I]** If the whole pipeline is being re-run, adding it when the container is
  first created avoids that.").
- The A3 chat suggests `--restart unless-stopped` on `docker run` (this chat mentions it too, at
  turn 29, as optional).

### 10.4 Stopping and coming back (turns 29, 35, 41)

```bash
docker stop retracerx-neo4j        # Ctrl+C first if `docker logs -f` is holding the terminal
exit
```

Then stop — never terminate — the instance (EC2 console: *Instance state → Stop instance*, or
`aws ec2 stop-instances --instance-ids i-xxxx`). The disk, repo, venv and `neo4j/data` survive.

Coming back (the chat's version, before the Elastic IP existed):

```bash
# laptop: update HostName in ~/.ssh/config with the new Public IPv4 DNS, then
ssh retracerx
docker start retracerx-neo4j          # data volume intact, comes back as-is
docker logs --tail 5 retracerx-neo4j  # confirm it's up
cd ~/YOUR_REPO && source .venv-data/bin/activate
export PATH="$HOME/.local/bin:$PATH"  # unless you added it to ~/.bashrc earlier
```

---

## 11. Enhancement hooks

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **One-shot bootstrap script** (`a0_setup.sh`) for Docker, `uv`, venv and the container | Turn 1 (offered) | Would make a fresh-machine re-run one command; never written. |
| H2 | **Pin the Python version in the repo** (`.python-version`) | Turn 19 | Stops the P3 failure recurring on another machine. |
| H3 | **Pin package versions** | **[I]** | The A0 install is unpinned; later status says a lock file exists. |
| H4 | **Keep import CSVs in a user-owned `import-src/` folder** and copy into `neo4j/import/` only for the load | Turn 37 | Same idea as the staging directory offered in the A3 chat; ends the ownership contest. |
| H5 | **Container restart policy** (`--restart unless-stopped`) | Turn 29 | Removes a manual `docker start` after each instance start. |
| H6 | **Elastic IP** | Turns 1, 29, 39 | Later done. Costs about $3.65 a month by the chat's figures. |
| H7 | **Credentials for pushing from the box**: scoped, short-lived PAT with the `cache` helper; revoke on teardown | Turns 13, 17 | Not set up in this chat. |
| H8 | **The GPU is idle** through Phase A; it is first used for embeddings in Phase D | Turn 1 | Cost consideration: a cheaper instance would do for A0–A8 **[I]**. |
| H9 | **Pin the Neo4j image tag** | **[I]** | `neo4j:5-community` resolved to 5.26.28 on 2026-07-14. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| check | result |
|---|---|
| Turns in the chat / turns read | 44 / 44 (0–43; the last page carried no continuation token) |
| User messages / rows in §3.2 | 22 / 22 |
| Exchanges / rows in §4 | 22 / 22 |
| Files written in the chat | 0 |
| Terminal outputs pasted / in App. C | 7 / 7 (turns 2, 8, 18, 20, 24, 34, 36); the one-line Docker version of turn 6 is in §3.2 |
| Hand-off texts / in App. E | 2 / 2 (turns 41, 43), verbatim |

### 12.2 Not recoverable **[U]**

- The uploaded how-to as it stood on the day (v1, before A1's errata were merged).
- Whether the optional steps were done: `~/.bashrc` PATH line, `.python-version`, Git identity, a PAT.
- Output of the Docker group and `hello-world` steps; whether the `git add .` at turn 36 was completed.
- The instance's launch settings beyond what the chat states (type, AMI family, user).

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` §2 and how-to v2.

**Agree:** instance type and user; Docker 25.0.14; Python 3.12.13 and `uv` at `~/.local/bin`; the
nine headline package versions; container name, image, server 5.26.28, credentials, 4G/4G, volume
paths; public repo cloned over HTTPS, push needs a PAT; `NEO4J_AUTH` only on an empty volume.

**Later changes** (flagged, not applied):

| # | item | this chat | project docs |
|---|---|---|---|
| R1 | Public address | Changes on every stop/start; update `HostName` | Elastic IP allocated; `HostName` stable. |
| R2 | Memory for the A3 import | Raise heap and page-cache to ~8G first | Never needed; container not recreated. |
| R3 | Docker daemon | "`systemctl enable --now docker`" given as a step | Daemon is enabled at boot and socket-activated; "supersedes any advice to `systemctl start docker`". |
| R4 | `.gitignore` | Four entries | Also `logs/`. |
| R5 | A1 preview | `set_doi` pins the release; `lcc=True`; record `__version__`; "100+ releases" | `set_doi` pins nothing; variant `full`; `__version__` is stale; two releases. |
| R6 | Early constraint | `REQUIRE n.id_curie IS UNIQUE` offered | `id_curie` does not exist; A3 keys on `id`. |

### 12.4 How this record was checked

- All 44 turns read; the message list and turn log were checked row by row against the turn numbers.
- The package list in App. C4 was counted: 78 lines, matching "Installed 78 packages".
- Dates cross-checked against the A3 chat's `docker ps` output (§8.4).
- Nothing was run: there are no scripts to test, and the commands need the EC2 machine.

---

## Appendix C — Terminal output as the user pasted it

Copied from the transcript. Redactions (`xxx.xx.xx…`, `redacted`) are as they appear in the stored
chat. One elision, marked, in C6.

### C1 — First SSH attempt (turn 2)

````
The authenticity of host ‘xxx.xx.xx…’ can't be established.
EDredacted key fingerprint is SHA256:redacted.
This key is not known by any other names
Are you sure you want to continue connecting (yes/no/[fingerprint])? fingerprint
Please type 'yes', 'no' or the fingerprint: yes
Warning: Permanently added ‘xxx.xx.xx…’ (EDredacted) to the list of known hosts.
ubuntu@‘xxx.xx.xx…’: Permission denied (publickey,gssapi-keyex,gssapi-with-mic).
````

### C2 — `uv` installer (turn 8)

````
downloading uv 0.11.28 x86_64-unknown-linux-gnu
installing to /home/ec2-user/.local/bin
  uv
  uvx
everything's installed!

source $HOME/.local/bin/env
bash: /home/ec2-user/.local/bin/env: No such file or directory
````

### C3 — Install attempt on the system Python (turn 18)

````
uv pip install optimuskg polars pyarrow rdkit duckdb neo4j pykeen requests
Using Python 3.9.25 environment at: .venv-data
  × No solution found when resolving dependencies:
  ╰─▶ Because the current Python version (3.9.25) does not satisfy Python>=3.12 and all
      versions of optimuskg depend on Python>=3.12, we can conclude that all versions
      of optimuskg cannot be used.
      And because you require optimuskg, we can conclude that your requirements are
      unsatisfiable.
````

### C4 — Successful install: the environment's exact contents (turn 20)

````
uv pip install optimuskg polars pyarrow rdkit duckdb neo4j pykeen requests
Using Python 3.12.13 environment at: .venv-data
Resolved 78 packages in 420ms
Prepared 78 packages in 17.04s
Installed 78 packages in 34.75s
 + alembic==1.18.5
 + backports-zstd==1.6.0
 + certifi==2026.6.17
 + charset-normalizer==3.4.9
 + class-resolver==0.7.1
 + click==8.4.2
 + click-default-group==1.2.4
 + colorlog==6.10.1
 + cuda-bindings==13.3.1
 + cuda-pathfinder==1.5.6
 + cuda-toolkit==13.0.3.0
 + dataclasses-json==0.6.7
 + docdata==0.0.5
 + duckdb==1.5.4
 + filelock==3.29.7
 + fsspec==2026.6.0
 + greenlet==3.5.3
 + idna==3.18
 + jinja2==3.1.6
 + joblib==1.5.3
 + mako==1.3.12
 + markupsafe==3.0.3
 + marshmallow==3.26.2
 + more-click==0.1.3
 + more-itertools==11.1.0
 + mpmath==1.3.0
 + mypy-extensions==1.1.0
 + narwhals==2.24.0
 + neo4j==6.2.0
 + networkx==3.6.1
 + numpy==2.5.1
 + nvidia-cublas==13.1.1.3
 + nvidia-cuda-cupti==13.0.85
 + nvidia-cuda-nvrtc==13.0.88
 + nvidia-cuda-runtime==13.0.96
 + nvidia-cudnn-cu13==9.20.0.48
 + nvidia-cufft==12.0.0.61
 + nvidia-cufile==1.15.1.6
 + nvidia-curand==10.4.0.35
 + nvidia-cusolver==12.0.4.66
 + nvidia-cusparse==12.6.3.3
 + nvidia-cusparselt-cu13==0.8.1
 + nvidia-nccl-cu13==2.29.7
 + nvidia-nvjitlink==13.3.33
 + nvidia-nvshmem-cu13==3.4.5
 + nvidia-nvtx==13.0.85
 + optimuskg==1.0.0
 + optuna==4.9.0
 + packaging==26.2
 + pandas==3.0.3
 + pillow==12.3.0
 + platformdirs==4.10.0
 + polars==1.42.1
 + polars-runtime-32==1.42.1
 + pyarrow==25.0.0
 + pykeen==1.11.1
 + pystow==0.8.21
 + python-dateutil==2.9.0.post0
 + pytz==2026.2
 + pyyaml==6.0.3
 + rdkit==2026.3.3
 + requests==2.34.2
 + scikit-learn==1.9.0
 + scipy==1.18.0
 + setuptools==83.0.0
 + six==1.17.0
 + sqlalchemy==2.0.51
 + sympy==1.14.0
 + tabulate==0.10.0
 + threadpoolctl==3.6.0
 + torch==2.13.0
 + torch-max-mem==0.1.4
 + torch-ppr==0.0.8
 + tqdm==4.68.4
 + triton==3.7.1
 + typing-extensions==4.16.0
 + typing-inspect==0.9.0
 + urllib3==2.7.0
````

### C5 — Neo4j first start (turn 24)

````
docker logs -f retracerx-neo4j
Warning: Folder mounted to "/data" is not writable from inside container. Changing folder owner to neo4j.
Changed password for user 'neo4j'. IMPORTANT: this change will only take effect if performed before the database is started for the first time.
2026-07-14 11:54:37.635+0000 INFO  Logging config in use: File '/var/lib/neo4j/conf/user-logs.xml'
2026-07-14 11:54:37.648+0000 INFO  Starting...
2026-07-14 11:54:38.478+0000 INFO  This instance is ServerId{redacted} (redacted)
2026-07-14 11:54:39.726+0000 INFO  ======== Neo4j 5.26.28 ========
2026-07-14 11:54:41.765+0000 INFO  Anonymous Usage Data is being sent to Neo4j, see https://neo4j.com/docs/usage-data/
2026-07-14 11:54:41.802+0000 INFO  Bolt enabled on 0.0.0.0:7687.
2026-07-14 11:54:43.129+0000 INFO  HTTP enabled on 0.0.0.0:7474.
2026-07-14 11:54:43.129+0000 INFO  Remote interface available at http://localhost:7474/
2026-07-14 11:54:43.131+0000 INFO  id: redacted
2026-07-14 11:54:43.132+0000 INFO  name: system
2026-07-14 11:54:43.132+0000 INFO  creationDate: 2026-07-14T11:54:40.806Z
2026-07-14 11:54:43.132+0000 INFO  Started.
````

### C6 — Stopping the container (turn 34)

````
(.venv-data) [ec2-user@ip- retracerx]$docker stop retracerx-neo4j
retracerx-neo4j
(.venv-data) [ec2-user@ip- retracerx]$ channel 5: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 6: open failed: connect failed: Connection refused
[18 more lines elided — the same two messages alternating, channel 5 / channel 6]
````

### C7 — `git add` (turn 36)

````
git add .
warning: could not open directory 'neo4j/import/': Permission denied
````

---

## Appendix D — Commands given in the chat that are not part of the main recipe

Copied from the transcript.

### D1 — Diagnosing the SSH failure (turn 3)

````bash
ssh -o User=ec2-user retracerx     # Amazon Linux
ssh -o User=ubuntu   retracerx     # Ubuntu / most Deep Learning AMIs

ls -l ~/.ssh/retracerx-key.pem
ssh-keygen -y -f ~/.ssh/retracerx-key.pem >/dev/null && echo "valid private key"

ssh -v retracerx
````

### D2 — Git on the box: credentials, branches, pushing (turns 13, 17)

````bash
# credential helper — pick one
git config --global credential.helper 'cache --timeout=28800'   # in-memory, 8h, nothing on disk
git config --global credential.helper store                     # persistent, PLAINTEXT in ~/.git-credentials

git config --global user.name  "Your Name"
git config --global user.email "you@example.com"   # use the email GitHub knows

git fetch origin                          # see what's on the remote
git switch feature-branch                 # if it exists remotely, this creates a local tracking branch
git switch -c my-new-branch               # or start a new branch on the box

git status        # sanity-check nothing huge/generated is staged
git add -p                                # stage selectively — review what you're committing
git commit -m "message"
git push -u origin my-new-branch          # -u sets upstream so later pushes are just `git push`
````

The push prompts for a username (GitHub name) and password (a PAT with *Contents: Write* on this
repo). The alternative the chat set out for private repos — SSH agent forwarding with
`ForwardAgent yes` in the `retracerx` block — was not used (turn 11).

### D3 — Elastic IP (turn 39)

Console: *EC2 → Network & Security → Elastic IPs → Allocate Elastic IP address* (defaults) →
select it → *Actions → Associate Elastic IP address* → resource type *Instance* → pick the instance
→ *Associate*. Then set `HostName` in `~/.ssh/config` to the Elastic IP once.

````bash
aws ec2 allocate-address --domain vpc
# note the AllocationId it returns, then:
aws ec2 associate-address --instance-id i-xxxxxxxx --allocation-id eipalloc-xxxxxxxx
````

To stop the charge the address must be *released* (Elastic IPs → select → Actions → Release).

### D4 — The optional early constraint and index (turns 27, 29) — not run

````cypher
CREATE CONSTRAINT id_unique IF NOT EXISTS FOR (n:Node) REQUIRE n.id_curie IS UNIQUE;
CREATE INDEX name_idx IF NOT EXISTS FOR (n:Node) ON (n.name);
````

### D5 — The A1 preview (turn 27) — not run in this chat

````python
import optimuskg
optimuskg.set_cache_dir("./data/okg_cache")
optimuskg.set_doi("doi:10.7910/DVN/IYNGEV")     # pin the specific release
nodes, edges = optimuskg.load_graph(lcc=True)
release = optimuskg.__version__                  # record this in your README/manifest
````

---

## Appendix E — The chat's own hand-off texts, verbatim

These exist only as chat messages, so they are reproduced in full, as written, including the points
later superseded (§7, §12.3).

### E1 — Restart checklist for A1 (turn 41)

> Here's a restart checklist for picking up at A1:
>
> - **Update `HostName` in `~/.ssh/config`** with the new Public IPv4 DNS from the EC2 console — the address changes on every stop/start (skip this step only if you allocated an Elastic IP).
> - **Reconnect:** `ssh retracerx` — the port tunnels (7474/7687) re-establish automatically from your config.
> - **Restart Neo4j:** `docker start retracerx-neo4j`, then `docker logs --tail 5 retracerx-neo4j` to confirm it reaches `Started.` (the data volume persists, so it comes back exactly as you left it).
> - **Go to the repo and activate the env:** `cd ~/YOUR_REPO && source .venv-data/bin/activate` — confirm with `python --version` showing 3.12.x.
> - **Ensure `uv` is on PATH:** `export PATH="$HOME/.local/bin:$PATH"` (only needed if you didn't add it to `~/.bashrc` earlier).
> - **Verify Neo4j is reachable** before doing real work: open `http://localhost:7474` on your laptop and log in `neo4j` / `retracerx`, or from the box run `docker exec -it retracerx-neo4j cypher-shell -u neo4j -p retracerx "RETURN 1 AS ok;"`.
> - **Then begin A1 — pin the DOI *first*:** the OptimusKG client loads *latest* by default across 100+ releases, so call `set_doi(...)` before `load_graph()` or your run isn't reproducible. Record the resulting `optimuskg.__version__` in your README/manifest.
> - **Expect the first `load_graph(lcc=True)` to be slow** — it pulls ~21M edges into `./data/okg_cache` (already gitignored). Keep everything in Polars/Parquet; don't `pandas.read_parquet` the full edge set.
> - **Cost hygiene:** the g6e bills by the hour while running — `docker stop retracerx-neo4j` and stop the instance (not terminate) when you break. GPU sits idle through A1 either way.
>
> One thing worth checking as you start, since your last session ended mid-git: run `git status` to confirm the `.gitignore` took and `neo4j/data`, `neo4j/import`, and `.venv-data` aren't staged before you commit any A1 work.

### E2 — A0 hand-off summary (turn 43)

> A0 handoff summary — everything below is already done and working:
>
> - **SSH access:** connecting via `ssh retracerx` using a named `Host` block in the local `~/.ssh/config` — key `retracerx-key.pem` at `chmod 400`, `IdentitiesOnly yes`, `ServerAliveInterval 60`. User is **`ec2-user`** (Amazon Linux GPU AMI — not `ubuntu`).
> - **Port tunneling:** `LocalForward` on **7474** (Neo4j browser) and **7687** (bolt) — Neo4j reachable at `http://localhost:7474` from the laptop while the SSH session is open. Ports 7474/7687 are deliberately **closed** in the security group; only 22 is open.
> - **Instance:** g6e.xlarge, Amazon Linux GPU AMI. Public IPv4 DNS **changes on every stop/start** (no Elastic IP allocated) — update `HostName` in the SSH config on reconnect.
> - **Docker:** pre-installed (v25.0.14), daemon enabled, `ec2-user` in the `docker` group — runs without `sudo`.
> - **Repo:** public personal repo **cloned over HTTPS, no credentials needed** for read. Pushing will require a PAT (Contents: Write) — GCM on the laptop doesn't carry over to the box. All work happens from the repo root.
> - **`.gitignore`** covers `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/`. The `neo4j/` mounts are container-owned, so `git add .` fails without these — they must stay ignored.
> - **Python env:** `.venv-data` on **Python 3.12.13** (system Python is 3.9 and is too old — `optimuskg` needs ≥3.12; `uv venv --python 3.12` handles it). `uv` lives at `~/.local/bin`; the installer's `env` file doesn't exist, so PATH is set via `export PATH="$HOME/.local/bin:$PATH"`.
> - **Packages installed** (78 total): `optimuskg==1.0.0`, `polars==1.42.1`, `pyarrow==25.0.0`, `rdkit==2026.3.3`, `duckdb==1.5.4`, `neo4j==6.2.0`, `pykeen==1.11.1`, `torch==2.13.0` + CUDA 13 wheels, `requests==2.34.2`.
> - **Neo4j:** container `retracerx-neo4j`, image `neo4j:5-community` (running 5.26.28), auth `neo4j`/`retracerx`, heap and page-cache both 4G, volumes mounted at `<repo>/neo4j/data` and `<repo>/neo4j/import`. Started clean and verified over the tunnel.
> - **Current state:** container stopped (`docker stop retracerx-neo4j`), instance stopped. Restart with `docker start retracerx-neo4j` — the data volume persists.
>
> Two things the next person should know that aren't obvious from the state alone: **`NEO4J_AUTH` only sets the password on an empty data volume**, so recreating the container against the existing `neo4j/data` won't reset it — the current password persists. And the how-to wants **heap/page-cache raised to ~8G before the A3 bulk import** (32 GB RAM on this box gives plenty of headroom); that means recreating the container with new env values when you get there.
>
> The A3 constraint/index (`id_unique`, `name_idx`) were **not** created — that's fine, A3 covers them.
