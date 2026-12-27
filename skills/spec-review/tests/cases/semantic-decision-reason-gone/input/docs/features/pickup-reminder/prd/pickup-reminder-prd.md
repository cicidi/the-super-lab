---
feature: pickup-reminder
type: prd
state: draft
health: active
owner: test
last_verified: 2026-12-26
---

# Pickup reminder — PRD

## Overview

A customer who ordered a parcel to a pickup point gets one reminder by email on the day the parcel can be collected. Since 2026-12-01 the shop also serves customers in Japan and Brazil, with pickup points in both countries.

## Goals and Success Metrics

Parcels are collected sooner. The measure is the share of parcels collected on the first day, which should rise above 60%.

## User Stories

As a customer, I read the reminder in the morning and collect the parcel on my way to work.

## Functional Requirements

- **PRD-A** A customer gets one reminder for each parcel, on the first day it can be collected.
- **PRD-B** The reminder names the pickup point and its opening hours.
- **PRD-C** A customer can switch reminders off in the account settings.

## Out of Scope

Reminders by text message.

## Resources Needed

One developer for one week.

## Change Log

| Date | Change |
|---|---|
| 2026-10-05 | First version |
| 2026-12-01 | Overview: customers in Japan and Brazil |
