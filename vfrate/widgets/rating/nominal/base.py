
from ..base import BaseRatingWidget
from .... import core


class BaseChoiceWidget(BaseRatingWidget):
    """
    Base widget for choosing an option (nominal rating)
    """
    
    # State of the widget
    state : dict[str, set[str]]
    
    state_class = core.states.SingleChoiceState
    state: core.states.SingleChoiceState
    
    @property
    def names(self) -> dict[str, str]:
        """
        Mapping of nominal keys to verbose display names
        """

        raise NotImplementedError()
    
    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        if self.state['choice'] is not None:
            return self.names[self.state['choice']]

        return ""


class BaseSelectionWidget(BaseRatingWidget):
    """
    Base widget for multiple selectable options (nominal rating)
    """
    
    # State of the widget
    state : dict[str, list[str]]
    
    @property
    def names(self) -> dict[str, str]:
        """
        Mapping of nominal keys to verbose display names
        """

        raise NotImplementedError()
    
    def get_details_for_title(self):
        """
        Gives details on the current state
        
        The resulting string is used appended to the declared widget title
        """

        count = len(self.state['selected'])

        if count > 1:
            return f"Multiple ({count})"
        if count == 1:
            return self.names[self.state['selected'][0]]

        return ""
