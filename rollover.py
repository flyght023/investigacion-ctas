"""Roll selection uses prior-session eligibility and known delivery dates."""
import pandas as pd


def schedule(rows, roll_days):
    active = None
    prior = None
    if roll_days < 1:
        raise ValueError("Use un colchón positivo antes de vencimiento o entrega")
    for date, daily in rows.groupby("date", sort=True):
        today = {item.contract: item for item in daily.itertuples(index=False)}
        if prior is not None:
            cutoff = date + pd.Timedelta(days=roll_days)
            eligible = prior.loc[
                (prior.last_trade > cutoff)
                & (prior.first_notice.isna() | (prior.first_notice > cutoff))
                & (prior.volume > 0)
            ]
            if active is not None and not eligible.contract.eq(active).any():
                old_expiry = prior.loc[prior.contract.eq(active), "last_trade"].iloc[0]
                eligible = eligible[eligible.last_trade > old_expiry]
            if active is None or not eligible.contract.eq(active).any():
                if eligible.empty:
                    if active is not None:
                        raise ValueError(f"{date.date()}: no hay siguiente contrato elegible")
                    prior = daily
                    continue
                chosen = eligible.iloc[0].contract
            else:
                chosen = active
            if chosen not in today or (active is not None and active not in today):
                raise ValueError(f"{date.date()}: faltan cotizaciones para ejecutar el roll")
            selected = today[chosen]
            if date >= selected.last_trade or (
                pd.notna(selected.first_notice) and date >= selected.first_notice
            ):
                raise ValueError(f"{date.date()}: metadatos de entrega cambiaron en la ejecución")
            yield selected, None if active is None or active == chosen else today[active]
            active = chosen
        prior = daily
