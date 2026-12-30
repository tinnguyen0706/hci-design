"""Search the complete HCI principle library."""

from _retrieval import parser, run


def main():
    cli = parser("search", "Search principles by task, concept, or criterion.", query=True)
    args = cli.parse_args()
    return run(args, cli)


if __name__ == "__main__":
    raise SystemExit(main())
