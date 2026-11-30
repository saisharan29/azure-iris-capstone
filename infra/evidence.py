"""Read-only live checks. Prints selected non-secret fields for screenshots."""
import argparse
import json
from datetime import datetime, timezone

from manage import ROOT, az, names


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part', choices=['foundation', 'runtime', 'queries', 'controls'])
    args = parser.parse_args()
    c = json.loads((ROOT / 'infra/config.json').read_text())
    n = names(c)
    az('account', 'set', '--subscription', c['subscription'], json_output=False)
    report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'part': args.part}
    if args.part == 'foundation':
        group = az('group', 'show', '-n', n['rg'])
        report['group'] = {k: group[k] for k in ('name', 'location', 'tags')}
        account = az('cosmosdb', 'show', '-g', n['rg'], '-n', n['cos'])
        report['cosmos'] = {k: account.get(k) for k in ('name', 'provisioningState', 'enableFreeTier', 'locations')}
        report['throughput'] = az('cosmosdb', 'sql', 'database', 'throughput', 'show', '-g', n['rg'], '-a', n['cos'], '-n', 'pipeline')['resource']['throughput']
        report['partition_key'] = az('cosmosdb', 'sql', 'container', 'show', '-g', n['rg'], '-a', n['cos'], '-d', 'pipeline', '-n', 'inferences')['resource']['partitionKey']
        report['resources'] = [{k: r.get(k) for k in ('name', 'type', 'location', 'tags')} for r in az('resource', 'list', '-g', n['rg'])]
    elif args.part == 'runtime':
        app = az('containerapp', 'show', '-g', n['rg'], '-n', n['api'])
        report['api_url'] = 'https://' + app['properties']['configuration']['ingress']['fqdn']
        report['scale'] = app['properties']['template']['scale']
        report['replicas'] = az('containerapp', 'replica', 'list', '-g', n['rg'], '-n', n['api'])
        function = az('resource', 'show', '-g', n['rg'], '-n', n['func'], '--resource-type', 'Microsoft.Web/sites', '--api-version', '2024-04-01')['properties']
        report['recent_url'] = 'https://' + function['defaultHostName'] + '/api/recent'
        report['function_config'] = function.get('functionAppConfig')
        report['functions'] = [f['name'] for f in az('functionapp', 'function', 'list', '-g', n['rg'], '-n', n['func'])]
        storage = az('storage', 'account', 'show', '-g', n['rg'], '-n', n['st'])
        report['dashboard_url'] = storage['primaryEndpoints']['web']
        report['output_blobs'] = [b['name'] for b in az('storage', 'blob', 'list', '--account-name', n['st'], '-c', 'output')]
        report['rejected_blobs'] = [b['name'] for b in az('storage', 'blob', 'list', '--account-name', n['st'], '-c', 'rejected')]
        report['poison'] = az('storage', 'message', 'peek', '--account-name', n['st'], '--queue-name', 'inference-requests-poison')
    elif args.part == 'controls':
        group = az('group', 'show', '-n', n['rg'])
        app = az('containerapp', 'show', '-g', n['rg'], '-n', n['api'])
        report['containers'] = [{k: container.get(k) for k in ('name', 'resources', 'probes')}
                                for container in app['properties']['template']['containers']]
        report['scale'] = app['properties']['template']['scale']
        report['cors'] = az('functionapp', 'cors', 'show', '-g', n['rg'], '-n', n['func'])
        storage = az('storage', 'account', 'show', '-g', n['rg'], '-n', n['st'])
        event = az('eventgrid', 'event-subscription', 'show', '-n', 'blob-to-dispatcher', '--source-resource-id', storage['id'])
        report['event_grid'] = {k: event.get(k) for k in ('name', 'provisioningState', 'filter', 'destination')}
        workspace = az('monitor', 'log-analytics', 'workspace', 'show', '-g', n['rg'], '-n', n['law'])
        report['workspace_cap'] = workspace['workspaceCapping']
        identity = az('identity', 'show', '-g', n['rg'], '-n', n['identity'])
        assignments = az('role', 'assignment', 'list', '--scope', group['id'], '--include-inherited')
        report['deploy_roles'] = [{k: role.get(k) for k in ('roleDefinitionName', 'scope')}
                                  for role in assignments if role['principalId'] == identity['principalId']]
        report['federation'] = az('identity', 'federated-credential', 'show', '-g', n['rg'], '--identity-name', n['identity'], '-n', 'github-production')
        report['budget'] = az('rest', '--method', 'get', '--url',
                              f"https://management.azure.com{group['id']}/providers/Microsoft.Consumption/budgets/project-budget?api-version=2023-11-01")['properties']
    else:
        workspace = az('monitor', 'log-analytics', 'workspace', 'show', '-g', n['rg'], '-n', n['law'])
        queries = {
            'inferences': 'AppTraces | where Message == "inference_completed" | extend inferenceId=tostring(Properties.inferenceId) | where isnotempty(inferenceId) | summarize UniqueInferences=dcount(inferenceId) by bin(TimeGenerated, 1h)',
            'slowest': 'AppTraces | where Message == "inference_completed" | extend File=tostring(Properties.fileName), DurationMs=todouble(Properties.durationMs) | top 5 by DurationMs desc | project TimeGenerated, File, DurationMs',
            'http': 'AppRequests | where toint(ResultCode) between (100 .. 599) | summarize Requests=sum(ItemCount) by ResultCode | order by Requests desc',
            'metrics': 'AppMetrics | summarize Samples=count() by Name',
        }
        for name, query in queries.items():
            report[name] = az('monitor', 'log-analytics', 'query', '-w', workspace['customerId'], '--analytics-query', query)
    target = ROOT / 'docs/evidence' / (args.part + '.json')
    target.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
