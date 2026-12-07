---
title: "Understanding Distributed Systems Still Matters in the Age of AI Agents"
date: 2026-12-07T20:32:59Z
draft: false
description: "Roberto Vitillo's Understanding Distributed Systems is the map I wish I'd had early in my software career, and it matters more now that AI agents write so much of the code."
tags: ["books", "reviews", "software-engineering", "ai", "distributed-systems"]
categories: ["productivity"]
url: /understanding-distributed-systems-still-matters-in-the-age/
---

I read Roberto Vitillo's [*Understanding Distributed Systems*](https://www.amazon.com/dp/1838430210?tag=joshuapsteele-20) (second edition, 2022) in 2024, about two years into my career as a software engineer. Until then, what I knew about distributed systems had come in pieces.

A lot has changed since then. Coding agents now write a big share of the code, and some teams run what people have started calling software factories: many agent loops working in parallel, fed by a queue of tasks and drained through a review gate into production. That's [Addy Osmani's description](https://addyosmani.com/blog/software-factories/), anyway, and it's a fair one.

Personally, I use Claude Code on a daily basis for both personal and work projects. And it now writes at least 90% of the code I'm responsible for. Plus, I'll often bounce architectural ideas and questions off of Claude and, honestly, I'm usually fairly satisfied with the responses.

So is a 2022 book about the fundamentals still worth your time? I think it's worth even more now than it originally was. Here's why, and then what the book does well and where it falls short.

## Why it matters more with agents, not less

**The judgment moved up to system shape.** When an agent can produce a working service in an afternoon, the scarce skill is knowing what to ask for and whether the result is right. Osmani's advice for teams running factories is to ["keep human judgment upstream on intent, system shape, and the quality bar."](https://addyosmani.com/blog/human-judgment-doesnt-leave-the-software/) You can't write a good spec for a system you don't understand, and you can't review an agent's design if you don't know what consistency model it just picked for you. Vitillo gives you that vocabulary: replication, partitioning, consistency, caching, failure. In order to use an AI agent well, *you* need to be an informed conversation partner, and Vitillo helps get you there.

**Agents are distributed systems.** An agent that calls tools is making remote calls, and remote calls fail in all the ways this book describes. At this year's AI Engineer World's Fair, Salman Munaf gave a talk titled ["AI Agents Are Just Distributed Systems Now."](https://ai.engineer/talks/hD9-V56FNRI-ai-agents-are-just-distributed-systems-now) His example: a timeout leaves the outcome unknown, so an agent that retries a timed-out refund might refund the customer twice. The fixes are old ones: idempotency keys, status checks, backoff, and compensating actions for steps that already happened. An [August 2026 paper](https://arxiv.org/pdf/2608.02645) tested a "verify before retry" wrapper for agent tool calls in a simulator. At high fault levels, duplicate actions in one workflow dropped from 72 percent to 20 percent.

Those ideas map straight onto Vitillo's chapters:

- Idempotency (chapter 5) for safe retries
- Sagas and the outbox pattern (chapter 13) for multi-step work that can fail halfway
- Timeouts, retries and circuit breakers (chapter 27)
- Rate limiting and load shedding (chapter 28), which is also how you keep a fleet of agents from hammering a service
- Logs and traces (chapter 32), now stretched to cover prompts, retrieved context and tool calls

## What the book does well

**It covers the whole landscape.** The book is organized in five parts: communication, coordination, scalability, resiliency and maintainability. It moves from network protocols and APIs through replication, partitioning, caching and messaging, and on to testing, deployment and monitoring. You see how the pieces depend on each other instead of learning each one in a silo.

**The explanations are clear.** I had only touched the surface of topics like consensus and fault tolerance. Vitillo breaks them down methodically, without drowning you in notation.

**It's readable.** That isn't a given in technical books. He strikes a good balance between rigor and readability.

## Where it falls short

**Breadth costs depth.** Container orchestration and microservices get fairly brief treatment. If you're specializing, you'll need more than this book.

**It sometimes assumes too much.** Some sections, especially Part II on coordination, jump into hard material without enough foundation for readers who don't already know the basics. At least, that was my own experience.

**There are no exercises or code samples.** I tend to learn best by applying what I read. But this one is easier to fix now: ask a coding agent to quiz you on a chapter, or to help you build a toy version of something like Raft leader election, then read every line it writes.

**It predates agents.** Nothing in it is about LLMs, and it won't tell you how to design an agent harness. Read it for the foundations, then read the newer material on agents with those foundations in hand.

## How it compares now

When I first read it, I compared it to Alex Xu and Sahn Lam's *System Design Interview* books (too many specific case studies for what I wanted) and Martin Kleppmann's *Designing Data-Intensive Applications* (too dense for me as I first slogged through the opening chapters). Vitillo sat in between.

Kleppmann and Chris Riccomini released a [second edition of *Designing Data-Intensive Applications*](https://martin.kleppmann.com/2026/03/24/designing-data-intensive-applications-2e.html) in March 2026. I haven't read the new edition yet, but I'd still start with Vitillo and move to Kleppmann for depth.

## Who it's for

Vitillo says it plainly on [the book's website](https://understandingdistributed.systems):

> If you are a developer working on the backend of web or mobile applications (or would like to be!), this book is for you. ... However, if you have several years of experience designing and building highly available and fault-tolerant applications that scale to millions of users, this book might not be for you. As an expert, you are likely looking for depth rather than breadth.

I'd add one group: anyone whose job is shifting from writing code to directing and reviewing agents that write it. The less code you type, the more you need to know what a good distributed system looks like.
