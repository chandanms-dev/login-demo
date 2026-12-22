# Learning cards: constitution

Source: [constitution](../constitution.md)

## Q: What is a service layer for?
A: It holds the business rules, so endpoints only deal with HTTP.
Tags: concept layering

## Q: What is feature envy and how do you fix it?
A: A method that uses another class's data more than its own. Move it to that class.
Tags: concept smell

## Q: What is a God class and how do you fix it?
A: A class that does too many jobs. Split it by responsibility.
Tags: concept smell

## Q: When should you catch an exception?
A: Only when the code can recover from it. Otherwise let the central handler log it and return a safe message.
Tags: when-to-use errors

## Q: What do you give up by skipping a repository layer over EF Core?
A: Queries are not in one place and services depend on EF Core, in exchange for less code.
Tags: trade-off layering
