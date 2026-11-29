"""Application settings — local-only Phase 01 configuration.

Canonical env-var names from RF-IMP-001 §5. Keep one meaning per name.
Never print full environment; redact secrets in diagnostics.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RULEFORK_",
        # Resolve the monorepo root env when uvicorn is launched from apps/backend.
        # Process environment variables still take precedence over this file.
        env_file=(str(Path(__file__).resolve().parents[5] / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Runtime environment guard — reject production in CLI/dev code
    env: str = "local"

    # Phase 00 dev slice flag
    dev_slice_enabled: bool = False

    # Supabase asymmetric JWT verification
    auth_issuer: str = ""
    auth_audience: str = ""
    auth_jwks_url: str = ""

    # Provider
    model_provider: str = "openai"
    model_id: str = ""  # Required for live calls; empty blocks dispatch
    model_api_key: str = ""
    live_probe_enabled: bool = False

    # Explicitly opt-in deterministic provider for local contract tests only.
    # This flag must never be enabled in a deployed environment.
    offline_test_mode: bool = False

    # Pricing (required for live calls; no default to force explicit review)
    model_input_usd_per_m: str = ""  # Decimal string; empty blocks dispatch
    model_output_usd_per_m: str = ""  # Decimal string
    model_price_date: str = ""  # ISO date e.g. 2026-11-26

    # Caps
    model_job_usd_cap: str = "0.50"
    model_daily_usd_cap: str = "10.00"
    probe_total_usd_cap: str = ""  # Mandatory for --execute

    # Request limits (from CLAUDE.md / TRD)
    model_timeout_s: int = 30
    model_max_calls: int = 3
    model_max_input_tokens: int = 24_000
    model_max_output_tokens: int = 6_000
    analysis_deadline_s: int = 120

    @field_validator("env")
    @classmethod
    def reject_production(cls, v: str) -> str:
        if v.lower() == "production":
            raise ValueError("Production environment rejected for local CLI/dev config")
        return v

    @property
    def input_rate(self) -> Decimal | None:
        """Decimal USD per million input tokens, or None when not configured."""
        s = self.model_input_usd_per_m
        if not s:
            return None
        d = Decimal(s)
        if d < 0:
            raise ValueError("Negative input rate")
        return d

    @property
    def output_rate(self) -> Decimal | None:
        """Decimal USD per million output tokens, or None when not configured."""
        s = self.model_output_usd_per_m
        if not s:
            return None
        d = Decimal(s)
        if d < 0:
            raise ValueError("Negative output rate")
        return d

    @property
    def job_cap(self) -> Decimal:
        return Decimal(self.model_job_usd_cap)

    @property
    def daily_cap(self) -> Decimal:
        return Decimal(self.model_daily_usd_cap)

    @property
    def total_cap(self) -> Decimal | None:
        if not self.probe_total_usd_cap:
            return None
        return Decimal(self.probe_total_usd_cap)

    def is_live_configured(self) -> bool:
        """True when all required live-call configuration is present."""
        return bool(
            self.live_probe_enabled
            and self.model_id
            and self.model_api_key
            and self.model_input_usd_per_m
            and self.model_output_usd_per_m
            and self.model_price_date
            and self.probe_total_usd_cap
        )

    def live_readiness_summary(self) -> dict[str, str]:
        """Safe summary with no secret values."""
        return {
            "model_provider": self.model_provider,
            "model_id": self.model_id or "(not set)",
            "live_probe_enabled": str(self.live_probe_enabled),
            "pricing_configured": str(
                bool(self.model_input_usd_per_m and self.model_output_usd_per_m)
            ),
            "price_date": self.model_price_date or "(not set)",
            "job_cap_usd": self.model_job_usd_cap,
            "daily_cap_usd": self.model_daily_usd_cap,
            "total_cap_configured": str(bool(self.probe_total_usd_cap)),
            "api_key_present": "(redacted — check env)",
        }
