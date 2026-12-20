"""Import all ORM model modules so they register on ``Base.metadata``."""

from msees.automotive import harness_models as automotive_harness  # noqa: F401
from msees.automotive import manufacturing_models as automotive_mfg  # noqa: F401
from msees.automotive import models as automotive_models  # noqa: F401
from msees.automotive.jig import models as jig_models  # noqa: F401
from msees.industrial import models as industrial_models  # noqa: F401
from msees.persistence import models  # noqa: F401
from msees.shared.connectivity import models as connectivity_models  # noqa: F401
from msees.shared.devices import models as devices_models  # noqa: F401
from msees.shared.drawing import models as drawing_models  # noqa: F401
from msees.shared.drawing import symbols as drawing_symbols  # noqa: F401
from msees.shared.endpoints import models as endpoints_models  # noqa: F401
from msees.shared.files import models as files_models  # noqa: F401
from msees.shared.wires import models as wires_models  # noqa: F401
