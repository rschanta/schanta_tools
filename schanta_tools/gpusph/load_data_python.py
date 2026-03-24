import re
import numpy as np
import pandas as pd
import xarray as xr
from pathlib import Path

def load_gpusph_data(data_dir):
    """
    Load GPUSPH particle outputs (PART_*.txt + time.txt) into an xarray Dataset.

    Parameters
    ----------
    data_dir : str or Path
        Path to the GPUSPH data folder containing:
        - PART_*.txt files
        - time.txt (two columns: timestep_index, time_value)

    Returns
    -------
    ds : xarray.Dataset
        Dataset with dimensions ('time', 'particle') and variables:
        ['ID', 'type', 'object', 'x', 'y', 'z', 'u', 'v', 'w', 'mass', 'density', 'pressure']
    """
    print('Started file compression...')
    
    
    data_dir = Path(data_dir)

    # Get all PART.txt files and sort them
    files = sorted(data_dir.glob("PART_*.txt"))
    if not files:
        raise FileNotFoundError(f"No PART_*.txt files found in {data_dir}")

    # Get the time step file
    time_file = data_dir / "time.txt"
    time_df = pd.read_csv(time_file, sep=r"\s+", header=None, names=["index", "time"])
    time_dict = dict(zip(time_df["index"], time_df["time"]))

    # --- 3. Infer structure from first file
    sample = pd.read_csv(
        files[0],
        sep=r"\s+",
        comment="#",
        header=None,
        index_col=None,
        engine="python",
    )
    n_particles = len(sample)
    n_vars = sample.shape[1]

    # Define what the columns are
    cols = ["ID", "type", "object", "x", "y", "z", "u", "v", "w", "mass", "density", "pressure"][:n_vars]

    # LOOP
    data_stack, timesteps = [], []
    for f in files:
        print(f'\tProcessing {f}')
        ts = int(re.findall(r"(\d+)", f.name)[-1])
        timesteps.append(ts)

        df = pd.read_csv(f, sep=r"\s+", comment="#", names=cols, header=None, index_col=None)
        data_stack.append(df.to_numpy())

    data = np.stack(data_stack, axis=0)

    # Merge in times
    time_vals = np.array([time_dict.get(ts, np.nan) for ts in timesteps])

    # Make the xarray
    ds = xr.Dataset(
        data_vars={name: (("time", "particle"), data[:, :, i]) for i, name in enumerate(cols)},
        coords={"time": time_vals, "particle": np.arange(n_particles)},
        attrs={"path": str(data_dir)}
    )

    print('Data from .txt files compressed to xarray succesfully :D')
    return ds



import re
import numpy as np
import pandas as pd
import xarray as xr
from pathlib import Path

def load_gpusph_data2(data_dir):
    """
    Load GPUSPH particle outputs (PART_*.txt + time.txt) into an xarray Dataset,
    handling variable particle counts (particles leaving or entering the domain).
    """
    print('Started file compression...')

    data_dir = Path(data_dir)

    files = sorted(data_dir.glob("PART_*.txt"))
    if not files:
        raise FileNotFoundError(f"No PART_*.txt files found in {data_dir}")

    # --- Load time mapping
    time_file = data_dir / "time.txt"
    time_df = pd.read_csv(time_file, sep=r"\s+", header=None, names=["index", "time"])
    time_dict = dict(zip(time_df["index"], time_df["time"]))

    # --- Detect column structure
    sample = pd.read_csv(files[0], sep=r"\s+", comment="#", header=None, index_col=None, engine="python")
    n_vars = sample.shape[1]
    cols = ["ID", "type", "object", "x", "y", "z", "u", "v", "w", "mass", "density", "pressure"][:n_vars]

    # --- First pass: collect all unique particle IDs
    all_ids = set()
    file_meta = []
    for f in files:
        ts = int(re.findall(r"(\d+)", f.name)[-1])
        df = pd.read_csv(f, sep=r"\s+", comment="#", names=cols, header=None, index_col=None)
        all_ids.update(df["ID"].astype(int))
        file_meta.append((ts, df))
    all_ids = np.array(sorted(all_ids))
    n_particles = len(all_ids)
    print(f"Detected {n_particles} unique particle IDs across {len(files)} timesteps.")

    # --- Allocate data array (NaN-filled)
    data = np.full((len(files), n_particles, n_vars), np.nan, dtype=float)

    # Map from ID → index
    id_to_idx = {pid: i for i, pid in enumerate(all_ids)}

    # --- Fill time slices
    timesteps = []
    for i, (ts, df) in enumerate(file_meta):
        timesteps.append(ts)
        for _, row in df.iterrows():
            pid = int(row["ID"])
            j = id_to_idx.get(pid)
            if j is not None:
                data[i, j, :] = row.to_numpy()
        print(f"\tProcessed {ts:05d}: {len(df)} particles")

    # --- Map timesteps to physical times
    time_vals = np.array([time_dict.get(ts, np.nan) for ts in timesteps])

    # --- Create Dataset
    ds = xr.Dataset(
        data_vars={name: (("time", "particle"), data[:, :, k]) for k, name in enumerate(cols)},
        coords={"time": time_vals, "particle": all_ids},
        attrs={"path": str(data_dir), "note": "missing particles = NaN"}
    )

    print('Data from .txt files compressed to xarray successfully :D')
    return ds
