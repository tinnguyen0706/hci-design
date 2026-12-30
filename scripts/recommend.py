"""Recommend scoped HCI principles for a platform and task."""

from _retrieval import parser, run


def main():
    cli = parser("recommend", "Find applicable principles for a task.", task_options=True)
    args = cli.parse_args()
    return run(args, cli, recommendation=True)


if __name__ == "__main__":
    raise SystemExit(main())
