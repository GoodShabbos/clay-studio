"""A rounded stone, .9 wide, standing on the ground. Options: colour"""


def make(c, colour="#A79F98"):
    c.ball(.45, colour, at=(0, 0, .36), squash=(1, .85, .82), turn=(0, 7, 20)); c.ball(.3, colour, at=(.17, -.06, .42), squash=(1, .9, .9))
