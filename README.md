# <img src="./docs/assets/fro-file.svg" width="28" height="32" alt=""> Fro

> **User Que:** *Which month had the most sales ?*

**Without Fro** &mdash; Sept

**With Fro**

![Gross sales minus refunds: August $1,200 - $300 = $900. September $1,100 - $50 = $1,050. September leads.](./docs/assets/sales-after-refunds.svg)

Create a file and add its first step.
```sh
fro new "Sales review"
fro add node "Sales review.fro" --name "Monthly sales" --prompt "Which month had the most sales?"
```

## What

A `.fro` file saves an AI answer with the data and steps behind it.

## Why

Two people can ask AI the same question and get different numbers. The work behind each answer gets buried in chat. A Fro file lets the team check where a number came from, agree on it, and use it as the starting point for the next question.
See the [workslop study by BetterUp Labs and Stanford Social Media Lab](https://www.betterup.com/workslop).

## Commands

| Command | What it does |
| --- | --- |
| `fro new [FILE]` | Creates a Fro file. Defaults to `Untitled.fro`. |
| `fro add node FILE --name NAME --prompt PROMPT` | Adds a step and prints its ID. Add `--input ID` for each step it depends on. |
| `fro help` | Lists the commands. Use `fro add node --help` for node options. |
| `fro hello` | Prints `hello`. |

## Roadmap

- [ ] Publish the `.fro` format specification so other tools can read and write Fro files.
- [ ] Let readers rerun a saved step and check its result.

## Install

*Releasing soon!*

Requires Python 3.12 or later.

```sh
pip install fridaybot-fro
```
