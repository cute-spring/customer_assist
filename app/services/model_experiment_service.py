from __future__ import annotations


class ModelExperimentService:
    def compare(self, experiment: str, variants: dict[str, dict]) -> dict:
        metrics: dict[str, dict] = {}
        for variant_name, result in variants.items():
            for metric, value in result.items():
                metrics.setdefault(metric, {})[variant_name] = value
        return {"experiment": experiment, **metrics}
