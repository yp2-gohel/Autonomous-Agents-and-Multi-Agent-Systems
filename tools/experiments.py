"""Reproducible headless experiments. Run each suite in a fresh process."""
import argparse
import csv
import json
from pathlib import Path
import sys
import time

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def save(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot(values, title, ylabel, path):
    plt.figure()
    for label, data in values.items():
        plt.plot(data, label=label)
    plt.title(title)
    plt.xlabel('Iteration / episode')
    plt.ylabel(ylabel)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def cellular():
    sys.path.insert(0, str(ROOT / '1-ws1/ca/src'))
    from algos.conway import ConwayRule
    from algos.highlife import HighLifeRule
    from envs.cellular_env import CellularEnvironment
    out = ROOT / '1-ws1/ca/results'
    out.mkdir(exist_ok=True)
    rows, summary, populations = [], [], {}
    initial = (np.random.default_rng(42).random((30, 30)) < .3).astype(np.int8)
    for rule in [ConwayRule(), HighLifeRule()]:
        env = CellularEnvironment({'grid': [''.join('O' if v else '.' for v in row) for row in initial], 'max_iterations': 100}, update_rule=rule)
        env.reset()
        counts = [int(initial.sum())]
        changed = []
        start = time.perf_counter()
        for step in range(100):
            before = env.grid.copy()
            grid, _, _, _ = env.step()
            counts.append(int(grid.sum()))
            changed.append(int(np.count_nonzero(grid != before)))
            rows.append(dict(rule=rule.name, iteration=step+1, live=counts[-1], change=counts[-1]-counts[-2], changed_cells=changed[-1]))
        elapsed = time.perf_counter()-start
        summary.append(dict(rule=rule.name, initial=counts[0], final=counts[-1], seconds=elapsed, stable=changed[-1] == 0))
        populations[rule.name] = counts
        fig, axes = plt.subplots(1, 2)
        for axis, image, title in zip(axes, [initial, env.grid], ['Initial', 'Final']):
            axis.imshow(image, cmap='binary'); axis.set_title(title)
        fig.suptitle(rule.name); fig.savefig(out / (rule.name+'.png')); plt.close(fig)
    save(rows, out/'populations.csv'); save(summary, out/'summary.csv')
    plot(populations, 'CA population: seed 42, dead boundaries, 30×30', 'Live cells', out/'population.png')
    plt.bar([r['rule'] for r in summary], [r['final'] for r in summary]); plt.ylabel('Final live cells'); plt.tight_layout(); plt.savefig(out/'final_population.png'); plt.close()
    (out/'analysis.md').write_text('Controlled experiment: identical seed 42, density 0.3, 30×30 grids, dead boundaries and 100 synchronous iterations.\n\n'+ '\n'.join(f"{r['rule']}: {r['initial']} → {r['final']} live cells; {r['seconds']:.4f} seconds; final fixed point: {r['stable']}." for r in summary)+'\n\nPopulation equality does not establish pattern equality. These observations cover one initial configuration and do not establish general superiority. HighLife adds births at six neighbours; both rules retain the same survival rule.', encoding='utf-8')


def navigation():
    sys.path.insert(0, str(ROOT/'2-ws2/ge/src'))
    from algos.a_star_core import AStarAgent
    from algos.q_learning_core import QLearningAgent
    from envs.grid_env import GridEnvironment
    out = ROOT/'2-ws2/ge/results'; out.mkdir(exist_ok=True)
    env = GridEnvironment(str(ROOT/'2-ws2/ge/config/environment.yaml'))
    np.random.seed(42)
    q = QLearningAgent(env.get_observation_space_size(), 4, epsilon=1., epsilon_decay=.99995)
    training = []
    start = time.perf_counter()
    for episode in range(5000):
        obs, info = env.reset()
        total = 0
        for step in range(env.max_steps):
            state = q.preprocess_observation(obs, env)
            action = q.get_action(state, action_mask=info.get('action_mask'))
            nxt, reward, term, trunc, info = env.step(action)
            q.update(state, action, reward, q.preprocess_observation(nxt, env), term or trunc, info.get('action_mask'))
            obs = nxt; total += reward
            if term or trunc: break
        training.append(dict(episode=episode, reward=total, steps=step+1, success=term, epsilon=q.epsilon))
    training_seconds = time.perf_counter()-start
    np.savez(out/'q_policy.npz', **q.get_state())
    save(training, out/'training.csv')
    for key in ['reward','steps','epsilon','success']:
        plot({key:[r[key] for r in training]}, 'Q-learning '+key, key, out/(key+'.png'))
    plot({'100 episode mean': np.convolve([r['reward'] for r in training], np.ones(100)/100, mode='valid')}, 'Moving average reward', 'Reward', out/'moving_average.png')
    evaluations = []
    for name in ['A*','Q-learning']:
        for seed in range(100):
            obs, info = env.reset(seed=seed)
            algo = AStarAgent(env) if name == 'A*' else q
            total, failed, movements, slips = 0, 0, 0, 0
            begin = time.perf_counter()
            for step in range(env.max_steps):
                action = algo.get_action(algo.preprocess_observation(obs, env), training=False, action_mask=info.get('action_mask'))
                nxt, reward, term, trunc, info = env.step(action)
                slips += int(info.get('slipped', False))
                failed += nxt['position'] == obs['position']; movements += nxt['position'] != obs['position']
                obs = nxt; total += reward
                if term or trunc: break
            evaluations.append(dict(algorithm=name, seed=seed, success=term, steps=step+1, reward=total, seconds=time.perf_counter()-begin, path_length=movements, failed_movements=failed, slips=slips, replans=getattr(algo, "replanning_count", 0)))
    save(evaluations, out/'evaluation.csv')
    summaries = []
    for name in ['A*','Q-learning']:
        group = [r for r in evaluations if r['algorithm']==name]
        summaries.append(dict(algorithm=name, **{k:float(np.mean([r[k] for r in group])) for k in ['success','steps','reward','seconds','path_length','failed_movements','slips','replans']}))
    save(summaries,out/'comparison.csv')
    for key in ['success','steps','reward','seconds']:
        plt.bar([r['algorithm'] for r in summaries],[r[key] for r in summaries]); plt.title('Evaluation '+key); plt.ylabel(key); plt.savefig(out/('comparison_'+key+'.png')); plt.close()
    (out/'analysis.md').write_text(f'Training: 5000 episodes, seed 42, alpha 0.1, gamma 0.99, epsilon 1.0, decay 0.99995 per transition, floor 0.01. Training seconds: {training_seconds:.4f}. Evaluation: 100 paired seeds, unchanged supplied grid and slip probabilities; no Q updates or exploration.\n\n'+json.dumps(summaries,indent=2)+'\n\nA* uses the supplied reward-derived costs, including negative goal costs; textbook optimality guarantees therefore do not apply. Q-learning depends on training coverage. Failed movements count unchanged positions, not all slips. Timing includes action computation and environment stepping.',encoding='utf-8')


def warehouse():
    sys.path.insert(0,str(ROOT/'3-open/src'))
    from warehouse import Warehouse
    out=ROOT/'3-open/results'; rows=[]
    for robots in [1,3,5]:
        for tasks in [8,16]:
            for seed in range(5):
                env=Warehouse(robots=robots,tasks=tasks,seed=seed,obstacles=[(5,y) for y in range(2,8)])
                start=time.perf_counter(); result=env.run()
                rows.append(dict(robots=robots,tasks=tasks,seed=seed,seconds=time.perf_counter()-start,**result))
    save(rows,out/'experiments.csv')
    plot({str(n)+' robots':[r['completion_rate'] for r in rows if r['robots']==n] for n in [1,3,5]},'Warehouse completion across task counts and seeds','Completion rate',out/'completion.png')
    plt.figure(); positions=np.array(env.history[-1]); plt.scatter(positions[:,0],positions[:,1],label='Robots'); plt.scatter([5]*6,list(range(2,8)),marker='s',label='Shelves'); plt.legend(); plt.title('Actual final warehouse state'); plt.savefig(out/'snapshot.png'); plt.close()
    (out/'analysis.md').write_text('30 runs: robot counts 1/3/5, task counts 8/16, seeds 0–4, 12×10 grid, fixed shelf wall and 1000 step cap. Sequential reservation prevents collisions; rotating priority and random backoff mitigate stalls without guaranteeing deadlock freedom.\n\n'+ '\n'.join(f"{n} robots: mean completion {np.mean([r['completion_rate'] for r in rows if r['robots']==n]):.3f}." for n in [1,3,5]),encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('suite',choices=['cellular','navigation','warehouse'])
    globals()[parser.parse_args().suite]()
