"""Florist model and bouquet-specialty timing logic."""

# @dataclass can also be used, but with @dataclass(eq=False)
class Florist:
    """
    Class for one florist in the shop. A florist may have a specialty bouquet that they can prepare faster.
    """
    
    def __init__(self, name, specialty=None):
        '''Initialises new Florist instance.'''
        self.name = name
        self.specialty = specialty

    def calculate_prep_time(self, bouquet_name, standard_time):
        """
        Return the minutes needed for this florist to make a bouquet. If the bouquet matches the florist's specialty, the time is reduced to half.
        """
        if self.specialty and self.specialty == bouquet_name:
            return standard_time // 2
        return standard_time

    def __str__(self):
        '''Returns florist's name and specialty.'''
        spec = f" (Specialty: {self.specialty})" if self.specialty else "" # Only show the specialty part when it exists
        return f"{self.name}{spec}"
