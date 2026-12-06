**English** | [Korean](rally-report-analysis.ko.md)

# Sample: a Rally report analysis written in Claude Desktop

This is an example of what an MCP client can write with the Rally report tools
`get_rally_report_list` and `get_rally_report_analysis`. Use it to see what to
expect; it is not validation evidence for this project.

**How it was made**

- Client: Claude Desktop (Windows) with the `.mcpb` extension bundle and
  **Rally report directory** set ([Rally report analysis](../docs/configuration.md#rally-report-analysis)).
- Report: one Rally 5.2.0 task report of a single-node Kolla-Ansible lab cloud,
  2026-12-06.
- Request:

  ```text
  Analyze the latest Rally report in detail and write a formal report in Markdown.
  ```

**What comes from where**

- The tools supplied the report data: results per service and workload,
  durations, atomic actions, iterations and the absence of errors.
- The model wrote the rest: the structure, interpretations such as the
  presumed hard-reboot fallback, the log check, the recommendations, and the
  external references (Nova configuration documentation, Launchpad bug). The
  tools neither produce nor check these, and this project has not verified
  them.
- Another model, request or report gives a different result.

The report follows unchanged.

---

# Rally Functional and Performance Validation Report

| Item | Details |
|---|---|
| Report | `kolla-single-full-2026-12-06T17-36-44UTC` (analyzed from JSON) |
| Task UUID | `80674624-586f-4a43-8753-73a63641cd3e` |
| Environment | OpenStack-Kolla-Single (single node, Kolla-Ansible) |
| Execution window | 2026-12-06 17:36:46 – 18:20:59 UTC (approx. 44 min 13 s) |
| Tool version | Rally 5.2.0 (report format 1.2) |
| Date of report | 2026-12-07 |

---

## 1. Executive Summary

- **Overall result: Healthy.** All 144 workloads passed SLA; 0 of 2,004 iterations failed; 0 context setup/cleanup errors.
- Scope: 31 scenario groups covering Keystone, Nova, Cinder, Neutron, Glance, Heat, Octavia, Barbican, Gnocchi, Placement, and in-guest execution (VMTasks).
- No workloads failed to reach requested concurrency, and none showed high spread (max/median ≥ 2.0).
- **One anomaly requiring verification:** `nova.soft_reboot_server` in `NovaServers.boot_and_bounce_server` took **123.189 s**, while the hard reboot in the same iteration took 2.275 s. The figure matches the pattern of a fallback to hard reboot after the Nova libvirt default soft-reboot wait (120 s) expires (see Section 6; presumed until confirmed by logs).
- Three observations (not performance degradation, for reference only): Octavia LB provisioning of 39–45 s, an unmeasured segment of approx. 1.2 s in the Keystone token validation scenario, and concurrency sensitivity of the Gnocchi read APIs.

---

## 2. Scope and Results by Service

| Service | Workloads | Failed workloads | Iterations | Failed iterations |
|---|---|---|---|---|
| Authenticate | 7 | 0 | 112 | 0 |
| KeystoneBasic | 12 | 0 | 122 | 0 |
| NovaServers | 15 | 0 | 151 | 0 |
| Nova other (Aggregates/AZ/Flavors/Hypervisors/Keypair/ServerGroups/Services) | 13 | 0 | 26 | 0 |
| CinderVolumes / VolumeTypes / Qos / VolumeBackups | 24 | 0 | 76 | 0 |
| NeutronNetworks / SecurityGroup | 13 | 0 | 98 | 0 |
| GlanceImages | 7 | 0 | 125 | 0 |
| HeatStacks | 15 | 0 | 45 | 0 |
| Octavia | 3 | 0 | 4 | 0 |
| Barbican (Secrets/Containers/Orders) | 9 | 0 | 116 | 0 |
| Gnocchi (all) | 7 | 0 | 112 | 0 |
| Quotas | 7 | 0 | 14 | 0 |
| ReadOnlyAPI (10 services) | 10 | 0 | 1,000 | 0 |
| VMTasks | 2 | 0 | 4 | 0 |
| **Total** | **144** | **0** | **2,004** | **0** |

- Sum of load durations: 1,600.2 s / sum of full durations: 2,429.9 s
- The 829.7 s difference (approx. 34%) is context setup/cleanup time (user and network creation/deletion, etc.).

**Note on SLA criteria:** The three workloads inspected in detail use only the `failure_rate` (0%) SLA criterion. "SLA pass" in this report therefore indicates **functional success**; response-time criteria (`max_seconds_per_iteration`, `max_avg_duration`, etc.) were not evaluated.

---

## 3. Functional Validation Results ([F] workloads)

All functional scenarios succeeded. Key lifecycle validations:

| Area | Validated items | Result |
|---|---|---|
| Nova | Server lifecycle (stop/start, soft/hard reboot, pause, suspend, lock, rescue, shelve), rebuild, snapshot, console output/URL, Floating IP, interface hot-plug, volume attach/extend, boot from volume snapshot | Pass |
| Cinder | Extend/update/clone/transfer, backup and restore (cinder-backup), incremental backup, upload to image, nested snapshots, encrypted volume types, QoS | Pass |
| Neutron | Network/subnet/port/router CRUD, security groups, Floating IP associate/dissociate, port binding | Pass |
| Glance | Upload/download/deactivate, interoperable import (glance-direct), boot from image | Pass |
| Heat | Stack CRUD, check/suspend/resume, snapshot/restore, outputs, AutoScaling (webhook scale up/down), network + server + volume stack | Pass |
| Octavia | Amphora LB create/stats/update/delete | Pass |
| Barbican / Gnocchi / Quotas | Secrets, containers, orders; archive policies, resources, metrics; Nova, Cinder and Neutron quotas | Pass |
| VMTasks | Boot → Floating IP → SSH → metadata check → delete; dd load inside guest | Pass |

VMTasks success confirms the full data plane is functional, including the metadata service, L3/Floating IP path, security groups, and SSH access.

---

## 4. Performance Analysis ([P] workloads)

### 4.1 Instance and Volume Provisioning

| Workload | Times × concurrency | Median (s) | 95%ile (s) | Max (s) |
|---|---|---|---|---|
| NovaServers.boot_and_delete_server (image-backed) | 20×4 | 9.417 | 14.200 | 14.510 |
| NovaServers.boot_server_from_volume_and_delete (volume-backed) | 15×4 | 15.776 | 20.330 | 20.331 |
| NovaServers.boot_and_delete_multiple_servers (multi_boot) | 5×1 | 14.133 | 19.428 | 20.251 |
| CinderVolumes.create_and_delete_volume (empty) | 20×4 | 4.652 | 4.720 | 4.795 |
| CinderVolumes.create_and_delete_volume (from image) | 20×4 | 6.777 | 6.912 | 6.968 |
| GlanceImages.create_and_delete_image | 20×4 | 3.911 | 5.516 | 5.693 |
| HeatStacks.create_and_delete_stack (no resources) | 20×4 | 4.829 | 5.400 | 5.981 |

- Single boot (`nova.boot_server` in boot_and_bounce) 6.394 s + delete 2.182 s ≈ 8.6 s, versus a median of 9.417 s for image-backed boot at concurrency 4: **latency increase under concurrency is minor**.
- Volume-backed boot is approx. +6.4 s (median) over image-backed boot. `nova.boot_server` accounts for 53% (8.57 s) of the iteration, which is assessed to include the image-to-volume conversion cost.
- Cinder volume creation shows very low variance (median-to-max difference under 0.2 s); the LVM thin backend is stable.

### 4.2 Networking

| Workload | Times × concurrency | Median (s) | 95%ile (s) |
|---|---|---|---|
| create_and_delete_networks | 20×4 | 0.612 | 0.651 |
| create_and_delete_ports | 20×4 | 2.956 | 3.346 |
| create_and_delete_routers | 20×2 | 3.704 | 4.566 |
| create_and_delete_floating_ips | 20×4 | 1.331 | 1.524 |

Router create/delete is relatively heavy (includes L3 agent namespace handling) but within a normal variance range.

### 4.3 Authentication and Read-only API Load (100 iterations × concurrency 10)

| Workload | Median (s) | 95%ile (s) | Max (s) |
|---|---|---|---|
| Authenticate.keystone (token issue) | 0.593 | 0.801 | 0.931 |
| KeystoneBasic.authenticate_user_and_validate_token | 2.390 | 2.795 | 3.058 |
| ReadOnlyAPI.gnocchi | 2.803 | 3.686 | 4.671 |
| ReadOnlyAPI.neutron | 2.388 | 3.072 | 3.447 |
| ReadOnlyAPI.nova | 1.653 | 1.973 | 2.047 |
| NovaServers.list_servers | 0.956 | 1.457 | 1.698 |
| ReadOnlyAPI.keystone | 1.188 | 1.505 | 1.690 |
| GlanceImages.list_images | 1.177 | 1.384 | 1.529 |
| ReadOnlyAPI.heat | 1.008 | 1.463 | 1.533 |
| ReadOnlyAPI.cinder | 0.973 | 1.236 | 1.343 |
| ReadOnlyAPI.placement | 0.887 | 1.171 | 1.414 |
| ReadOnlyAPI.glance | 0.788 | 1.015 | 1.132 |
| ReadOnlyAPI.octavia | 0.773 | 1.033 | 1.172 |
| ReadOnlyAPI.barbican | 0.681 | 1.005 | 1.093 |
| BarbicanSecrets.create_and_delete | 0.624 | 0.786 | 0.912 |
| GnocchiMetric.create_delete_metric | 0.585 | 0.723 | 1.024 |

Note: ReadOnlyAPI scenarios call a different number of APIs per service, so values are not an absolute cross-service comparison. Use them for trend comparison of the same scenario across future runs.

---

## 5. Slowest Atomic Actions

| Workload | Action | 95%ile (s) | Share of iteration |
|---|---|---|---|
| NovaServers.boot_and_bounce_server | nova.soft_reboot_server | 123.189 | 62% |
| Octavia.create_and_delete_loadbalancers | octavia.wait_for_loadbalancers | 44.851 | 96% |
| Octavia.create_and_update_loadbalancers | octavia.wait_for_loadbalancers | 38.882 | 96% |
| Octavia.create_and_stats_loadbalancers | octavia.wait_for_loadbalancers | 38.786 | 96% |
| NovaServers.boot_and_bounce_server | nova.shelve_and_unshelve_server | 23.740 | 12% |
| NovaServers.boot_and_bounce_server | nova.stop_and_start_server | 17.913 | 9% |
| NovaServers.boot_and_rebuild_server | nova.rebuild_server | 17.153 | 65% |
| NovaServers.boot_and_delete_multiple_servers | nova.boot_servers | 15.351 | – |
| NovaServers.boot_and_bounce_server | nova.rescue_and_unrescue_server | 15.321 | 8% |
| CinderVolumeBackups.create_incremental_volume_backup | cinder_v3.create_backup (×2) | 14.407 | 62% |

---

## 6. Anomaly Details

### 6.1 [Verification required] Soft reboot took 123 s — presumed hard-reboot fallback

**Facts (from report data)**

| Action | Duration (s) |
|---|---|
| nova.boot_server | 6.394 |
| nova.stop_and_start_server | 17.913 |
| **nova.soft_reboot_server** | **123.189** |
| nova.reboot_server (hard) | 2.275 |
| nova.pause_and_unpause_server | 4.471 |
| nova.suspend_and_resume_server | 4.362 |
| nova.rescue_and_unrescue_server | 15.321 |
| nova.shelve_and_unshelve_server | 23.740 |
| Total iteration | 199.995 |

- Image: `cirros-0.6.3-x86_64`, flavor: `m1.tiny`, 1 iteration / concurrency 1.
- Workload started at 2026-12-06T17:40:19 UTC. The soft reboot window is approximately 17:40:44 – 17:42:48 UTC (after boot and stop/start).

**Basis for assessment**

- If the guest does not shut down after a soft reboot request, the Nova libvirt driver falls back to a hard reboot. The wait is controlled by `[libvirt] wait_soft_reboot_seconds`, default 120 s.
- Nova soft reboot depends on guest OS ACPI handling; if the guest does not respond, a hard reboot is performed after a default 2-minute wait, as also described in the Tempest-related bug tracker.
- The measured 123.189 s ≈ 120 s (wait) + hard reboot time (2.275 s in this run) + approx. 0.9 s, numerically consistent with the fallback pattern.

**Impact**

- Not a functional failure (SLA pass). However, the scenario only guarantees a "final return to ACTIVE", not a "successful soft reboot".
- This action alone accounts for 62% of the iteration and approx. 2 minutes of total task time.

**Verification (minimum check to determine the cause branch)**

Purpose: confirm from the nova-compute log whether the soft reboot actually fell back to a hard reboot.

```bash
grep -n "soft reboot" /var/log/kolla/nova/nova-compute.log | grep "2026-12-06 17:4"
```

| Result | Meaning |
|---|---|
| Warning `Failed to soft reboot instance. Trying hard reboot.` present | Fallback confirmed. The guest (CirrOS) did not respond to the ACPI shutdown request within 120 s; the cause narrows to the guest side or the wait-time setting |
| No such warning; only normal soft reboot logs | No fallback. Guest shutdown/restart itself was slow; investigation shifts to hypervisor or guest boot latency |

Note: If log timestamps are recorded in local time, adjust the grep time pattern accordingly. Remediation steps are intentionally omitted until the result is confirmed.

### 6.2 [Observation] Octavia LB provisioning 39–45 s

- In all three Octavia workloads, `octavia.wait_for_loadbalancers` accounts for 96% of the iteration.
- An amphora-based LB transitions to ACTIVE only after its service VM (amphora) boots, so this wait is dominated by amphora instance boot time. No errors or retries were recorded.
- No baseline (SLA) is defined; recording the current values as a baseline is recommended.

### 6.3 [Observation] Unmeasured segment in the Keystone token issue + validate scenario

| Segment | Avg (s) |
|---|---|
| keystone_v3.fetch_token | 0.543 |
| keystone_v3.validate_token | 0.653 |
| Total iteration | 2.406 |
| **Not covered by atomic actions** | **approx. 1.21** |

- The full iteration is roughly twice the sum of atomic actions (approx. 1.2 s). The gap is presumed to be processing not instrumented as atomic actions by Rally (client/session creation, etc.), but its breakdown cannot be confirmed from report data alone.
- Compared with a plain token issue (Authenticate.keystone, median 0.593 s), this does not indicate a Keystone response-time problem. 0 failures.

### 6.4 [Observation] Concurrency sensitivity of Gnocchi read APIs

- `ReadOnlyAPI.gnocchi` has the highest median among ReadOnlyAPI scenarios at 2.803 s. `gnocchi.list_metrics` has a median of 1.555 s (approx. 55% of the iteration); `list_resources` 0.764 s.
- Iterations #37–#40 temporarily rose to 4.4–4.7 s, while the final iterations #97–#100 (as concurrency tapered off) dropped to 1.5–1.9 s, indicating response time varies with the number of concurrent requests.
- As metric/resource counts grow, list-type response times may increase accordingly; trend comparison in the next run is recommended.

---

## 7. Report Limitations

- Rally records cleanup failures only as warning logs; they are not reflected in the report. Leftover resources cannot be determined from this report.
- No baseline report was available, so trend/regression analysis was not performed. This is the only report in the report directory.
- The report does not contain OpenStack/Kolla version information.

---

## 8. Conclusion and Recommendations

**Conclusion:** In the single-node environment, functional validation across all core service areas passed without failure, and no errors, unreached concurrency, or high-spread behavior were observed under concurrency levels of 4–10. No failure indicators requiring immediate operational action were found.

**Recommendations**

| Priority | Item | Details |
|---|---|---|
| 1 | Verify soft-reboot fallback | Perform the log check in Section 6.1 and decide follow-up based on the result |
| 2 | Check for leftover resources | Verify whether Rally-created resources (e.g., name prefix `s_rally_`) remain across servers, volumes, networks, and LBs |
| 3 | Register baseline | Designate this report as the baseline and run `baseline` comparison in the next run (newly failed workloads, 95%ile changes) |
| 4 | Consider performance SLAs | Only failure_rate is currently evaluated. Adding response-time criteria such as `max_avg_duration` to key [P] workloads would allow SLA-based automatic detection of performance regressions |

---

## Appendix. References

- Source Rally report: `kolla-single-full-2026-12-06T17-36-44UTC.json` / `.html`
- Nova `[libvirt] wait_soft_reboot_seconds` default of 120 s and hard-reboot fallback behavior: OpenStack Compute configuration documentation (Grizzly admin guide libvirt options table), openstack-manuals nova-libvirt options table
- Guest ACPI dependency of soft reboot and hard reboot after a 2-minute wait: Launchpad Bug #1014647
