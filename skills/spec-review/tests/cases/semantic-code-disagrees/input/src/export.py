"""Export orders as CSV."""


def to_csv(orders):
    lines = ["id,customer,comment"]
    for order in orders:
        lines.append(",".join([str(order["id"]), order["customer"], order["comment"]]))
    return "\n".join(lines) + "\n"
