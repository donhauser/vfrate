
from .. import core
from pathlib import Path

from typing import List, Optional


class FileHandler:
    """
    Helper class for managing file recent files
    """

    RECENT_FILES_LIMIT = 10

    _current_file: Optional[Path]

    def __init__(self):
        self.settings = core.utils.application_settings()
        self._current_file = None
    
    @property
    def current_file(self):
        """
        The currently (most recently) opened file
        """
        
        return self._current_file
    
    @current_file.setter
    def current_file(self, path):
        """
        Sets the currently (most recently) opened file and adapts the recent files settings accordingly
        """
        self._current_file = Path(path)

        files = [self.current_file] + [x for x in self.get_recent_files() if x != self.current_file]

        self.settings.setValue('recentFileList', files[:self.RECENT_FILES_LIMIT])
    
    def get_recent_files(self) -> List[Path]:
        """
        Lists the recently opened files
        """

        return [Path(x) for x in self.settings.value('recentFileList', []) if Path(x).exists()]
