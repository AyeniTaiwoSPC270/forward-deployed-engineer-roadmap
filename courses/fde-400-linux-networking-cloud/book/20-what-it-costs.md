# 20 · What it costs

> A cloud bill is a log of every decision made in the last month. Reading it is a form of debugging, and it is one of the fastest ways to find waste.

## The five lines that dominate

1. **Compute** — instances running. Most of it is idle.
2. **Storage** — disks attached to instances that were deleted but not their volumes.
3. **Data transfer** — especially out of the provider, and through NAT gateways.
4. **Managed services** — databases, logging platforms, load balancers, all billed hourly.
5. **Observability** — log ingestion, metrics, and retention. Regularly 10–20% of a bill and invisible on the architecture diagram.

The order of savings, in practice: delete what is idle, right-size what is busy, cut data movement, then renegotiate. Teams usually start at step four.

## Reading a bill

```bash
aws ce get-cost-and-usage \
  --time-period Start=2028-01-01,End=2028-02-01 \
  --granularity MONTHLY --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE
```

Then, for one service, group by usage type and by tag. Tagging is the difference between "compute costs $4,200" and "the analytics team's cluster costs $3,100 and is 12% utilised".

If the account has no tagging policy, that is your first finding. Two tags — `owner` and `environment` — make every later conversation possible.

## The idle inventory

```bash
# instances that are not running
aws ec2 describe-instances --filters Name=instance-state-name,Values=stopped

# volumes not attached to anything
aws ec2 describe-volumes --filters Name=status,Values=available

# elastic IPs not associated
aws ec2 describe-addresses --query 'Addresses[?AssociationId==null]'

# load balancers with no targets
aws elbv2 describe-target-groups --query 'TargetGroups[].TargetGroupArn' | head
```

Each of those bills monthly while doing nothing. An afternoon of this audit commonly finds hundreds of dollars a month in a mid-sized account, and it is the least controversial work you can do: nobody defends an unattached disk.

## Right-sizing with evidence

For each instance, you need CPU and memory over 30 days. Cloud metrics give CPU; memory needs an agent. Without memory data, right-size on CPU only and say so.

Rules of thumb from real estates: below 15% CPU average with low peaks means halve it. Above 70% average means it is the bottleneck. Between: leave it and look at the p99.

Do it in a staging change first, then one instance in production, then the fleet. A right-sizing programme that starts by halving every machine is how an FDE causes an outage in week two.

## The data transfer traps

- **NAT gateway per gigabyte.** Pulling large container images or logs through NAT on every boot can cost more than the compute. Fix: a VPC endpoint for the registry and for object storage.
- **Cross-zone traffic.** A load balancer in three zones distributing to three zones bills for every crossing. Fine, and worth knowing.
- **Cross-region replication** of logs or backups at scale. Usually intentional; sometimes a default.
- **Egress to the internet** for user downloads. Fix: a CDN, which is cheaper per gigabyte and faster.

## The observability bill

Log ingestion is priced per gigabyte, and application logs can produce tens of gigabytes a day. Three controls:

1. **Log levels.** Debug in production for ten minutes, not ten days.
2. **Sampling.** Full records for errors, sampled records for successful requests.
3. **Retention.** 30 days hot, 1 year in cold storage. Nobody reads day 200.

A team that logs every request body and keeps it for a year will eventually be asked why observability costs more than compute. The answer is in the settings, and it is fixable in an afternoon.

## Budgets and alarms

Set a budget with an alert at 80% of expected spend, and a daily anomaly alarm. Cost incidents are real incidents: a retry loop, a runaway autoscaler, or a misconfigured lifecycle rule can multiply a bill in a weekend.

```bash
aws budgets create-budget --account-id <id> --budget file://budget.json
```

`budget.json` needs an `BudgetLimit` and a `NotificationsWithSubscribers` entry. Turn it on in every account you touch, and tell the customer you did.

## Presenting it

When you report cost work, three columns persuade: current monthly, change, and risk. "Removed 14 unattached volumes and 3 idle instances: −$310/month, no service affected" is a sentence a manager can repeat. "Optimised the infrastructure" is not.

:::resources
WATCH | AWS Cost Explorer Tutorial | https://www.youtube.com/results?search_query=aws+cost+explorer+tutorial | 25 min; grouping, filtering, forecasting
WATCH | Cloud Cost Optimisation Explained | https://www.youtube.com/results?search_query=cloud+cost+optimization+explained | 30 min; where the money actually goes
READ | AWS — Well-Architected Cost Optimization pillar | https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html | the checklist to run quarterly
:::

:::practice "Find $100"
1. List unattached volumes, idle instances, and unassociated addresses in an account you can see. Price them.
2. Group last month's bill by service and by tag. Name the top three and the one that surprised you.
3. Estimate the NAT gateway cost of pulling a 1 GB image on 50 boots a day.
4. Write a one-paragraph cost finding with a number and a risk statement.
:::

:::checklist
- I know the five lines that dominate a bill.
- I can find idle resources in four commands.
- I know the data transfer traps, especially NAT.
- I set a budget alarm in every account I touch.
- I report cost work with numbers and risk.
:::
