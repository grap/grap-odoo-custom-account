This module extends the functionality of account moves to changes
default behaviour that doesn't fit with GRAP needs.

- 'To Check' field on ``account.move`` model is now available only for accountant.
- Also add a new field on ``account.journal``. 'New Move To Check'. If enabled
  new account moves will be mark as 'To Check', if created by non accountant people.
