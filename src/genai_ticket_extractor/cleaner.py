from pathlib import Path

import pandas as pd

TEXT_COLUMNS: tuple[str, ...] = ("customer_email", "subject", "body")


def load_tickets(path_name: Path) -> pd.DataFrame:
    if not path_name.exists():
        raise FileNotFoundError(f"Ticket File not found:{path_name}")
    df: pd.DataFrame = pd.read_csv(path_name)
    return df


def normalize_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    cleaned: pd.DataFrame = df.copy()
    for col in TEXT_COLUMNS:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype("string").str.strip()
    if "customer_email" in cleaned.columns:
        cleaned["customer_email"] = cleaned["customer_email"].str.lower()
    return cleaned


def drop_invalid_tickets(deduped: pd.DataFrame) -> pd.DataFrame:
    deduped = deduped.drop_duplicates(subset=["ticket_id"], keep="first")
    valid_body = deduped["body"].notna() & (deduped["body"] != "")
    return deduped.loc[valid_body].copy()


def clean_ticket_pipeline(file_name: Path) -> pd.DataFrame:
    df = load_tickets(file_name)
    df = normalize_text_columns(df)
    df = drop_invalid_tickets(df)
    df["customer_email"] = (
        df["customer_email"].replace("", pd.NA).fillna("unknown@message.local")
    )
    df["subject"] = df["subject"].replace("", pd.NA).fillna("No Subject")
    return df.reset_index(drop=True)


if __name__ == "__main__":
    result = clean_ticket_pipeline(Path("data/raw_tickets.csv"))
    print(f"cleaned rows{len(result)}")
    print(result[["ticket_id", "customer_email", "subject", "body"]])
