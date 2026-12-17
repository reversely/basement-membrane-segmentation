from nomad_harness.contrast_probe import average, interpret, paired_field


def test_interpretation_requires_native_gain_and_retention():
    def finding(untouched, retention):
        return interpret({'original':{'F':untouched},'half':{'F':untouched+retention},
                          'F_retention':retention})
    assert finding(.1,.1)=='native benefit with improved retention'
    assert finding(0,.1)=='perturbation-specific'
    assert finding(.1,0)=='native benefit without improved retention'
    assert finding(-.1,-.2)=='no faint-site advantage'


def test_undefined_effect_propagates_across_fields():
    def scores(f):
        return dict(dice=.5,precision=.5,recall=.5,R=.5,F=f,P=None)
    first = dict(original=scores(.4),half=scores(.3))
    second = dict(original=scores(.3),half=scores(.1))
    diff = paired_field(first,second)
    assert diff['F_retention']>0
    assert diff['original']['P'] is None
    assert average([diff,paired_field(first,first)])['original']['P'] is None
