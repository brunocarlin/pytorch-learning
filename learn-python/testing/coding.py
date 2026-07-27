class Backend:

    def __init__(self):
        self.experiments = []

class Experiment:

    def __init__(self, name, screen):
        self.name = name
        self.screen = screen

    def describe(self):
        return f"{self.name} on {self.screen}"


exp = Experiment("Dark Mode", "Home")

print(exp.describe())


backend = Backend()

backend.experiments.append(
    Experiment("Dark Mode", "Home")
)

backend.experiments.append(
    Experiment("Red Button", "Checkout")
)


for experiment in backend.experiments:
    print(experiment.name)


from dataclasses import dataclass
from datetime import date

@dataclass
class Experiment:
    name: str
    screen: str
    start: date
    end: date


def overlaps(exp1, exp2):

    return (
        exp1.start <= exp2.end
        and
        exp2.start <= exp1.end
    )


class Backend:

    def __init__(self):
        self.experiments = []

    def add_experiment(self, new):

        for current in self.experiments:

            if current.screen != new.screen:
                continue

            if overlaps(current, new):
                raise ValueError("Experiments overlap")

        self.experiments.append(new)


exp1 = Experiment(
    "Dark Mode",
    "Home",
    date(2025,1,1),
    date(2025,1,15)
)

exp2 = Experiment(
    "Light Mode",
    "Home",
    date(2025,1,12),
    date(2025,1,13)
)

backend = Backend()

backend.add_experiment(exp1)

backend.add_experiment(exp2)


def overlap(exp1,exp2):
    return (
        exp1.start <= exp2.end 
        and 
        exp2.start <= exp1.end
    )

@dataclass
class Experiment:
    name:str
    screen:str
    start:date
    end:date


exp1 = Experiment(
    "Dark Mode",
    "Home",
    date(2025,1,1),
    date(2025,1,15)
)

exp2 = Experiment(
    "Light Mode",
    "Home",
    date(2024,1,12),
    date(2024,1,13)
)

class ExperimentManager:

    def __init__(self):
        self.experiments = []

    def add_experiment(self,new:Experiment):
        
        for i in self.experiments:

            if i.screen != new.screen:
                continue

            if overlap(i,new):
                raise ValueError('they overlap')

        self.experiments.append(new)

    def get_active_experiments_day(self,day):

        list_experiments = []
        for experiment in self.experiments:
            if experiment.start <= day and experiment.end >= day:
                list_experiments.append(experiment)
        return list_experiments
    
    def remove_experiment_name(self,name):

        for experiment in self.experiments:
            if experiment.name == name:
                self.experiments.remove(experiment)

    def find_by_screen(self,screen):
        
        list_experiments = []
        for experiment in self.experiments:
            if experiment.screen == screen:
                list_experiments.append(experiment)
        
        return list_experiments

    
    def sort_experiments(self):

        self.experiments.sort(key = lambda experiment: experiment.start)

                





tests = ExperimentManager()

    

tests.add_experiment(exp1)

tests.add_experiment(exp2)

tests.get_active_experiments_day(date(2025,1,1))

tests.remove_experiment_name('Dark Mode')

tests.find_by_screen('Home')

tests.sort_experiments()


class someclass:

    def __init__(self,name):
        self.name = name



testing = someclass('namess')


from dataclasses import dataclass
from datetime import date
@dataclass
class dados:
    name: str
    tester:str
    dater:date



jj = dados('oi','dados',date(2025,1,1))
jjj = dados('oi','dados',date(2024,1,1))

listar = [jj,jjj]

listar.sort(key = lambda e: e.dater)

listar