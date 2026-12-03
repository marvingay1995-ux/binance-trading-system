# BTC-089 — Linux security environment preparation

## Decision, scope and evidence boundary

Assessment date: 3 December 2026, Africa/Lagos. Repository:
`marvingay1995-ux/binance-trading-system`. Verified main baseline:
`8ca8148d5594a2657625b61e9673a1f3e07b4d53`, the merge of PR #79.
Branch: `feature/btc-089-linux-environment-preparation`. The only repository
change authorized by this milestone is this document. Existing workspaces,
historical evidence, SQLite records, authorization gates and risk limits are
preserved. No runtime, test, dependency, configuration or workflow changes.

Recommendation: evaluate a **new, dedicated WSL2 Ubuntu environment first as a
conditional capability trial**, after separately authorized provisioning. Do not
assume that WSL2 provides the required isolation. Prefer a dedicated local Linux
VM if WSL2 cannot demonstrate the specified kernel controls, independent resource
caps and separation from Windows. No suitable local Linux environment was
positively identified today. Provisioning and controlled execution are NO-GO
under this milestone; this document is preparation, not permission to activate.

**Operational controls verified: 0/12. Independent security review: incomplete.**
AI assistance and passing CI are not independent security certification.

Only read-only local inventory commands and authorized GitHub repository/CI
operations were used. No install, WSL enable/update/launch, VM creation/start,
elevation, firewall change, local Linux guest command execution, socket/DNS/TLS test, Binance
access, authentic data, credentials, backtest, trading, Docker, deployment or
spending occurred. Listing WSL registrations was not launching a distribution.

## Verified code/test baseline

[Post-merge CI run 47074390502](https://github.com/marvingay1995-ux/binance-trading-system/actions/runs/47074390502),
job **144141711176**, reports the exact main SHA above, completed success:
**710 tests in 5.510s, OK**, no failures/errors/skips. Its log identifies Ubuntu
26.04.1 LTS, runner image ubuntu-26.04 version 20261122.9.1 and CPython 3.12.16.
These are historical CI observations, not observations of a local Linux guest.
No kernel version, cgroup delegation, seccomp policy or egress enforcement was
established by that log. GitHub token `contents: read` is not a statement of Linux
UID, sudo rights or kernel capabilities.

The merge's tree `66e762a01734361cbb0794ce67594203b841342c` matches the accepted
BTC-088E tree. A separate local Git worktree was created at the exact merge
commit, leaving the prior workspace unchanged. No new baseline source transfer,
dataset or database was created or modified.

The complete existing Windows suite was run unchanged with CPython 3.12.16:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s tests -v
```

The resolved Windows interpreter was
`C:\Users\HP\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`;
the command above abbreviates that executable as `python`.

Result: **710 tests in 7.455s; 29 failures, 17 errors, 16 existing skips**
(648 successful). All 46 failure/error identifiers match the earlier Windows
baseline transcript exactly. The inherited POSIX filesystem/process assumptions
remain outside this document-only scope; they were not bypassed, weakened or
fixed. Historical targeted Windows coverage was 120/120, not a complete Windows
pass. Linux CI is the successful full-suite evidence. The same unchanged suite
must also pass on the exact published BTC-089 head; its run/job/SHA are returned
in the completion report after publication, not inferred from baseline CI.

## Actual local discovery

Installed/visible components, query failures and enforcement evidence are separate
categories. A failed inventory command does not prove a feature is absent.

| Area | Observed evidence | Interpretation / unknowns |
|---|---|---|
| Windows | Registry ProductName Windows 10 Pro, EditionID Professional, DisplayVersion 22H2, build 19045 revision 6466 | Host OS metadata only. Security servicing/ESU/support status not assessed; must be established before adversarial execution. |
| Architecture | OS X64, process X64; PowerShell 7.6.9 | Suitable instruction width for a proposed amd64 guest; not virtualization evidence. |
| CPU | Registry Intel Core i5-7200U CPU @ 2.50GHz; runtime exposes 4 logical processors | Physical core count, VT-x/SLAT capability and firmware enablement remain unknown; do not infer them from the model name. |
| Memory | .NET GC reports total available memory budget 8,459,083,776 bytes, about 7.88 GiB | This is a process-runtime budget, **not measured free physical RAM** or a verified installed-RAM value. Host total/free physical memory queries unavailable. |
| Storage | Local fixed NTFS C: total 255,388,270,592 bytes; available 92,760,010,752 bytes, about 86.39 GiB | Snapshot only; recheck before reserving a guest disk. No disk was allocated. |
| Effective privileges | WindowsPrincipal administrator role false; administrator SID absent from current token groups | No usable administrator token observed. No elevation attempted. This does not inventory every possible separate administrator account. |
| WSL executable | C:\Windows\System32\wsl.exe exists; file/product version 10.0.19041.3636 | Executable presence is not a usable WSL2 installation. Version refers to the Windows executable, not a Linux kernel/Store WSL version. |
| WSL status | `wsl --status` exits 50 with empty output | Status unavailable; do not translate this alone into a particular enabled-feature state. |
| WSL version/list | `--version`, `--list --verbose`, `--list --running --quiet` each exit 1 and emit installer-oriented usage help | No valid version or distribution/running-state list obtained. No distribution was launched. |
| WSL registrations | No HKCU Software\Microsoft\Windows\CurrentVersion\Lxss key observed | No current-user distribution registration detected; not proof about all users or unsupported inventory paths. |
| Host services | WslService, LxssManager, vmcompute and vmms queried by name: ObjectNotFound | Those named service objects were not found. No service was started/stopped. Does not independently establish firmware or optional-feature states. |
| WSL package | Get-AppxPackage unavailable: CommandNotFoundException | Store-package inventory unknown, not a zero-package assertion. |
| Other hypervisors | Hyper-V PowerShell module not found; vmrun.exe, VBoxManage.exe and qemu-system-x86_64.exe not found on PATH; no matching VirtualBox/VMware/QEMU entries observed in the queried machine uninstall views | No managed VM capability positively identified; PATH/module/registry searches are incomplete installation inventories. No VM was enumerated by booting it. |
| WMI/CIM | Win32_Processor, Win32_OperatingSystem and Win32_ComputerSystem queries unavailable: CimException, HResult -2146233088 | Firmware virtualization, hypervisor-present state, physical RAM/free RAM and CPU topology remain unknown. No elevated retry. |
| Linux kernel / Python | No already-accessible local running Linux guest identified; no Linux command invoked | Local kernel/Python versions unknown. Existing CI's Python version does not fill this gap. |
| Linux controls/tools | No local guest inspection | Namespace support/delegation, cgroups v2/controllers, seccomp, no_new_privs, mount restrictions, nftables/iptables and privilege availability all unknown; enforcement entirely unverified. |

Read-only sources included selected registry properties, RuntimeInformation,
Environment.ProcessorCount, GC.GetGCMemoryInfo, DriveInfo for fixed local C:,
WindowsPrincipal/WindowsIdentity token groups, Get-Command, Get-Service,
Get-Module -ListAvailable, the WSL status/list/version queries, and bounded local
Get-CimInstance queries with five-second operation timeouts. No environment-variable
dump, process command-line census, credential file or account secret was read.
UTF-16 NULs in WSL help were removed for interpretation; help is not runtime data.
Privileged optional-feature queries were not attempted after the token check.

## Environment comparison and selection gates

This is an engineering proposal based on the inventory, not a vendor support or
current vulnerability attestation. No online installer/catalog lookup was made.

| Candidate | Isolation / reproducibility | Cost and privileges | Decision |
|---|---|---|---|
| WSL2 with dedicated Ubuntu | A Linux-kernel environment is a candidate, but Windows interop, drive mounts, shared WSL state and networking complicate containment. Pin distro/kernel/packages/configuration; prove every required control. | Proposed no paid software/service. Enabling features, obtaining a kernel/distro and initial privileged setup require separate owner/admin authority. Actual prerequisites unknown today. | First conditional capability trial. Not operationally selected until kernel controls, per-session caps, filesystem and host separation pass. No existing usable instance detected. |
| Dedicated local Linux VM | A separately configured guest kernel and per-VM CPU/RAM/disk/NIC controls offer a clearer proposed boundary. Disable shared folders, clipboard, host integration, forwarding and external NICs for the test snapshot. Still requires enforcement/escape tests. | Proposed use of an existing licensed/available local hypervisor only; no license purchase. A compatible hypervisor, firmware support, memory and administrator operator are unverified. | Fallback, and preferable for adversarial work if WSL constraints cannot be proven. No VM creation or host feature enablement authorized now. |
| Existing GitHub Actions Linux | Reproducible source SHA/offline tests; ephemeral moving runner image and inherited networking/environment are not an attested sandbox. No persistent supervisor or demonstrated delegated security controls. | Existing authorized workflow only; no paid plan, new runner or capacity purchased. OS privileges and account capacity not assumed from CI success. | Continue offline regressions only. Not selected as the operational adversarial environment. |

Before any provisioning, an authorized administrator must confirm firmware/SLAT,
optional-feature states, a supported/patched host, genuinely free physical RAM,
free disk, and permission to administer the new guest. Do not elevate this agent
or change firmware/settings in BTC-089. A host support/subscription gap is a
blocker, not permission to purchase coverage or bypass hardware requirements.

After separately approved guest creation, inspect the already-running guest's
kernel/configuration, Python/OpenSSL/package versions, cgroup mount/controllers
and delegation, seccomp support, no_new_privs, namespace support and available
ip/unshare/setpriv/prlimit/nftables tooling. File/tool presence is availability
evidence only. Installation acceptance is separate from enforcement acceptance.
If a required control is unavailable, stop; do not weaken it or use Docker.

WSL-specific gates: use a new dedicated distro, disable Windows automount and
interop/Windows PATH in that distro, expose no existing workspace/credentials,
and prevent external/host network paths in the test namespace. Whole-guest
resource caps must not silently change other WSL distributions. If the installed
version offers only global settings, obtain explicit approval for that wider
impact or choose the VM alternative. No global `.wslconfig`, global shutdown or
existing distribution is changed by this proposal.

## Proposed configuration — not applied or authorized for execution

| Boundary | Proposed setting / acceptance condition |
|---|---|
| Dedicated guest | Candidate name BTC089-Ubuntu, proposed Ubuntu 24.04 LTS amd64 family. Exact point release, source URLs, hashes, support status and package manifest must be reviewed before provisioning; not asserted latest or currently installed. |
| Host headroom | Confirm at least 4 GiB truly free physical RAM before starting a proposed 2 GiB/2-vCPU guest. Guest disk cap 24 GiB and at least 40 GiB host free space remaining. Today's disk snapshot fits that arithmetic; RAM/virtualization evidence is missing. Stop rather than spend or exceed approved caps. |
| Identity | New non-login worker identity btc-sec-worker with locked password/no sudo, proposed UID 61088; fixture identity 61089, privileged setup/supervisor separated. Check UID/name collisions first; do not alter existing accounts. Drop worker capabilities and supplementary groups; no_new_privs required. |
| Process isolation | Private PID/mount/network/IPC/UTS namespaces established by a reviewed supervisor; user namespace policy explicitly verified. No privilege-bearing/trading imports or executable host tools available to the worker. No namespace escape assumptions based on Python mocks. |
| Network | Session namespace has loopback only, no veth/external interface/default route, and a verified default-drop input/output/forward policy. Permit only approved loopback fixture flows. No Windows host gateway, DNS forwarding, proxy, port forwarding or inherited listening socket. No host-global firewall change. |
| Loopback proposal | TLS fixture 127.0.0.1:18443; malformed HTTP fixture 127.0.0.1:18080. IPv6 ::1 equivalents only after IPv6 controls verified. Ports not bound/probed/reserved in BTC-089; future namespace-specific availability check required. Never bind 0.0.0.0 or ::. |
| Resolver substitute | Default: in-process scripted resolver, no DNS listener or query. Optional later scenario: namespace-local 127.0.0.1/::1 port 15353 TCP/UDP, only if separately authorized; never consult a real resolver. |
| TLS substitute | Invented local certificates/CA in test-only fixture storage/context. No import into Windows/Linux system or production trust, no reuse of real service keys. Creation and handshake require future explicit permission. |
| Worker limits | Preserve BTC-088 declaration: 67,108,864 bytes (64 MiB), CPU time 2 s, one process/task, 16 open files. Proposed cgroup v2 memory.max=67108864, memory.swap.max=0, pids.max=1; RLIMIT_CPU=2, RLIMIT_NOFILE=16. CPU rate proposal cpu.max="50000 100000". Verify accounting; do not silently raise limits if Python/TLS cannot fit. |
| Session resources | At most one session, one worker, two fixture processes and one supervisor; proposed aggregate pids.max=8, memory.max=1 GiB, scratch cap 16 MiB and sanitized evidence cap 1 MiB/session. Fixture budgets do not replace or increase worker caps. Guest OS processes are outside this session subtree. |
| Deadlines | Existing transport budget remains 5 s including DNS/retry/cleanup, connect/TLS <=2 s, read <=3 s, maximum two attempts, 8192 cumulative header bytes and 8192 body bytes. One scenario/session, outer setup/evidence/teardown watchdog 60 s; the outer cap never extends a successful transport's 5 s deadline. No unattended loop. |
| Termination | Supervisor outside worker limits owns process group and session cgroup; verify terminate/kill/wait/reap/descriptor release with PID identity protection. Feature-check cgroup.kill/pidfd or an independently reviewed alternative. No global killall or stopping unrelated processes. A cleanup/deadline miss fails the scenario, never becomes a verified control. |
| Filesystem | Approved source/module/stdlib bundle at /opt/btc-market-watcher-security/source/<sha>, read-only. Exclude .git, Windows mounts, existing SQLite/datasets/reports and secrets. Private mount namespace, no writable source/home, restrictive umask 077 and resource-limited private tmp/proc views. |
| Scratch/evidence | New /var/lib/btc-market-watcher-security/scratch/<32hex-session> and evidence/<same-session>, mode 0700; files 0600. Worker writes only its scratch, supervisor owns evidence. No directory reuse/reset, no existing trading record mount or deletion. |
| Environment | Construct an allowlisted clean environment, not a copy of the host/job environment: fixed locale/TZ, narrow PATH, isolated scratch HOME if needed, PYTHONNOUSERSITE=1 and PYTHONDONTWRITEBYTECODE=1. No inherited API/Git/cloud credentials, loader overrides, proxies or production trust overrides. Do not log excluded values. |
| Syscalls | Reviewed seccomp policy plus no_new_privs and capability removal; deny privilege/namespace/mount/ptrace escape and unneeded process creation. Kernel support, policy loading and allowlist compatibility must be proven; tool names or a Seccomp field alone are insufficient. |
| Dependencies | Pin reviewed guest image/kernel/Python/OpenSSL/OS packages and hashes, identify trust-store provenance and produce a current vulnerability assessment. No new paid service. No unresolved critical/high finding accepted for later execution by inference from this document. |

### Harness compatibility limitation

The frozen production resolver rejects loopback/non-global addresses and the
request remains pinned to data-api.binance.vision:443. Its external entry points
remain disabled. Do not relax those policies, add a destination override, import
test roots into production trust or patch an authorization gate to make a local
fixture connect. A future, separately reviewed **test-only** harness/adapter must
be structurally separated and explicitly authorized before any real loopback IO.
This milestone adds no such code. Positive fixture results will establish only
their stated local scope, not production DNS/trust or real-service behavior.

## TS-001 through TS-012 preparation matrix

All twelve remain operationally **unverified**. The third column is a future
evidence requirement, not a test executed or authorized by BTC-089.

| Control | Preparation / proposed scenario | Required future evidence and present gap |
|---|---|---|
| TS-001 Fixed request | Retain canonical BTCUSDT GET, 1h/4h, limit 3, valid endTime; negative overrides/subclasses | Exact request bytes and denied mutations at frozen SHA. Current offline tests exist; no native session claimed. |
| TS-002 Resolver/pin | Script mixed/special answers, rebinding, mismatched peers and timeout; no real DNS | Broker transcript, selected pin/expiry and actual bounded rejection. Loopback policy negatives and substitutes cannot prove external DNS/peer positive behavior. |
| TS-003 TLS | Isolated test CA with expired/untrusted/wrong-host/downgrade fixtures | Test-only context/trust manifest, handshake outcomes and cleanup; no production roots changed. Real production trust-store behavior remains separate. |
| TS-004 Address classes | Frozen IPv4/IPv6 special/mapped/scoped/non-global table, plus loopback-denial cases | Versioned policy and exact positive/negative results; never dial external addresses to prove classification. |
| TS-005 OS restrictions | Unprivileged worker, namespace/cgroup/seccomp/read-only mounts, closed egress; escape negatives | Actual UID/caps, namespace IDs, routes/rules, cgroup accounting, mount and syscall denials. Availability/delegation unknown today. Any deny-probe must be separately bounded and remain inside a verified closed namespace. |
| TS-006 Limits/deadlines | Partial/truncated streams, cumulative byte/retry exhaustion and stalls | Independent monotonic measurements, CPU/RSS/task/fd counts, kill/reap times, zero residual workers. 60 s outer session does not satisfy a missed 5 s operation deadline. |
| TS-007 Schema/Decimal | Registered invented three-candle rows; malformed UTF-8/JSON/OHLCV/count negatives | Fixed input hashes, Decimal/schema rejection and no rejected raw admission. No authentic data or profitability evaluation. |
| TS-008 Clock/candles | Script uncertainty, UTC boundary/grace, stale/open/missing/duplicate rows | Frozen clock model, timestamp expectations and rejection/admission evidence. Real clock-source uncertainty not established by synthetic timestamps. |
| TS-009 Quarantine | Atomic/no-overwrite/symlink/integrity/provenance/failure-injection scenarios in new scratch | Mode/UID/inode/digest results, preservation of existing sentinel evidence, cleanup receipts and no research ingestion. No existing records used. |
| TS-010 Authority/shutdown | Missing/expired/replayed test-only permission, cancellation, crash and kill/rollback | Exact approved local harness/config/session/expiry, rejection before spawn/admission, one-use ledger and shutdown receipts. Future permission record is not installed; production launch remains denied. |
| TS-011 Inventory/reproduction | Pin source and OS/toolchain manifest; static review and current vulnerability evidence | Exact commands, dependency/trust fingerprints, CI identifiers, findings disposition and reviewer status. 710 CI passes do not certify environment enforcement. |
| TS-012 Integrated harness | One explicitly authorized loopback scenario using verified OS boundaries | Preflight egress-denial evidence before fixture sockets, synchronized positive/negative results, complete teardown and residual findings. Harness/OS backend not yet implemented/approved. |

Evidence manifest must include exact source/harness/config hashes, guest/kernel
identity and image provenance, command/case ID, clock start/end, process birth
identity, namespace/cgroup/rule/mount/seccomp evidence, measured resource usage,
sanitized outcomes and raw hashes of invented inputs. Record failures and missing
evidence; never promote simulations or capability declarations to measured status.
Do not dump environment values, credentials, memory, unrelated process arguments
or authentic responses. Keep the bounded supervisor-owned report after cleanup.

Cleanup is confined to the newly created session paths, groups and namespaces.
Verify resolved paths and ownership/inodes before removing scratch; never traverse
symlinks or erase a parent directory, source checkout, old evidence or database.
On uncertain ownership/teardown, fail closed and preserve a sanitized incident
record for review rather than retrying execution or deleting uncertain objects.

## Missing prerequisites and BTC-090 authorization boundary

Blockers: no usable local Linux instance identified; non-admin token; unknown
firmware/SLAT/optional-feature/support status and free physical RAM; unverified
kernel controls/delegation/tools; no reviewed native isolation/test-only harness;
no pinned provisioning/vulnerability manifest. No current target is operationally
ready. This does not reopen the accepted BTC-088 code-only findings.

An exact installation command/manifest cannot honestly be frozen from an installer
stub and unavailable hardware inventory. Do not substitute an unreviewed "latest"
download or blanket `wsl --install` approval. BTC-090 needs the following separate
owner authorizations; neither is granted by publication/merge of this document.

### BTC-090A: owner/admin-assisted prerequisite inventory only

Proposed owner statement:

> I authorize BTC-090A to obtain administrator-assisted read-only evidence of the
> host's firmware virtualization/SLAT, Windows optional features, security support,
> installed/free physical memory and existing guest inventory. Do not enable
> features, install software, change firmware/firewall settings, start a guest,
> reboot, access credentials or execute transport tests. Return the evidence and
> an exact pinned provisioning manifest for separate review. Do not elevate
> autonomously or request passwords through chat.

### BTC-090B: separately reviewed provisioning, not controlled tests

Only after A passes, the owner must approve a resolved manifest naming the guest
route (dedicated WSL2 Ubuntu or specific existing licensed VM hypervisor), exact
image/package/kernel versions, official artifact URLs and verified hashes, new
guest/storage/account identifiers, configuration diffs and rollback scope.
The proposed authorization contract is:

- One new BTC089-Ubuntu environment; 2 GiB, 2 vCPU and 24 GiB disk cap, required
  host headroom above; no alteration of any pre-existing guest, record or account.
- Explicitly name any required Windows WSL/VirtualMachinePlatform/Hyper-V feature
  enabling and administrator interaction. Firmware changes, host-wide settings,
  impact on other WSL distributions and any reboot each need explicit approval;
  never infer them from approval to create a distro.
- Grant only the specific official OS/package acquisition and guest-boot traffic
  required by the reviewed manifest, or use verified offline media. This is an
  explicit provisioning-only exception, not permission for Binance, application,
  test-fixture or general external traffic. No paid plan/license/hardware purchase,
  Store sign-in or API credentials requested by this plan.
- Approve configuration of the new guest identities, clean environment, isolated
  filesystem, cgroups, namespaces, seccomp and guest/session-local deny rules above.
  Do not modify Windows/global firewalls. Reject unsupported mechanisms instead
  of relaxing limits. Keep host integration and provisioning NIC/egress disabled
  in the final test snapshot; preserve rollback evidence of every approved change.
- Permit read-only post-provision inspection, **not** fixture socket creation,
  DNS, TLS handshakes, adverse execution/escape tests, production entrypoint/gate
  changes, authentic data, strategy evaluation, trading, Docker or deployment.
  Do not start persistent runners. Return installed-capability evidence and stop.

This contract is not executable authorization while guest choice, artifact hashes,
feature diffs, administrator operator and rollback/reboot impact remain unresolved.
A later BTC-091-style controlled-test authorization must separately pin the exact
harness/configuration SHA, loopback endpoints, test CA/resolver, TS subset, one
scenario/session, resource limits, 60 s session/5 s transport budgets, expiry,
single-use record, scratch/cleanup/evidence scope and zero external egress.

## Completion criteria and recommendation

BTC-089 can complete as documentation when only this file differs from the exact
main baseline, existing source/tests/gates/limits remain identical, a draft PR
targets main, and the existing Linux offline suite passes all 710 tests at the
published head. The final commit/PR/run/job identifiers are returned after those
checks. No installation or operational control is accepted by that result.

Proceed to owner review of this preparation document and the BTC-090A prerequisite
inventory scope. Do not provision from this milestone or authorize controlled
testing until a concrete approved manifest and measurable environment exist.

**Operational controls verified: 0/12. Independent security review: incomplete.**
