# Codebook gaps

`config/codebook.yaml` was not in the repository when this ran, so no gap list against the codebook could be made. Run `python3 -I scripts/explore/crosswalk.py` after the codebook is committed; this file will then list each crosswalk category with the codebook codes that appear to cover it, and the categories no code covers, ranked by keyword candidate rate.
