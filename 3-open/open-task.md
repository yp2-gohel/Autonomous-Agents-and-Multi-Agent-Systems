# Open Task Solution

#TODO: Use this folder to develop your open task.

## Implemented proposal

Multi-Agent Warehouse Robot Navigation and Task Allocation System. Autonomous
robots collect and deliver packages on a configurable grid. State comprises
position, carrying status, assigned task and utilisation counters. Task allocation
uses nearest pickup distance; navigation uses A* and occupied-cell reservations.

The design tests whether additional robots improve throughput under shared-space
constraints. Thirty controlled runs compare 1, 3 and 5 robots with 8 and 16 tasks
using five seeds. Mean completion rates were 1.000, 0.994 and 0.975 respectively.
Increasing robot count introduced congestion and some unfinished tasks. See the
CSV for delivery times, movements, utilisation, steps and measured runtime.

The scheduler rotates priority and introduces random backoff after stalls.
Collision prevention is checked after every simulated tick. The model assumes
instantaneous pickup and delivery and sequential movement within each tick.
It offers no completeness guarantee on congested layouts.

Tutor topic approval: **Pending**. Tutor feedback: **Pending**.
Checkpoint completion and assessment signatures: **Pending**.
