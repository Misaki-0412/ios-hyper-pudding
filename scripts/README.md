# Host-side tooling

Reserved for reviewed tools that can validate upstream pins, licenses, documentation consistency and build prerequisites without interacting with a phone. Prefer read-only operations and explicit inputs, avoid network installation by default, and reject missing/ambiguous values.

No executable scripts or automated firmware/flash tools are included. Future scripts must document dependencies, expected exits, side effects, test coverage and safe failure behavior. Never collect or publish private device data.
