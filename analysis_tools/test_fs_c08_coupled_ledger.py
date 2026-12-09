import unittest
from fs_c08_coupled_ledger import audit, FIELDS, PASS, PATCH


def step(t=1, dt=1, old=100):
    state,fluid,volume,mold=FIELDS
    vals={
        state:dict(dt_s=dt,deltaMetalVolume_m3=-0.1),
        fluid:dict(deltaInternalEnergy_J=-10*dt,nativeEnergySolveConductionOut_W=10),
        volume:dict(dt_s=dt,transport_m3=0.02,conversion_m3=-0.1,densityChange_m3=-0.02),
        mold:dict(dt_s=dt,previousMoldEnergy_J=old,moldEnergy_J=old+10*dt,
            deltaMoldEnergy_J=10*dt,nativeStorageRate_W=10,discreteConductionOut_W=-10,
            nativeBoundaryHeatOut_W=-9,boundaryMinusOperator_W=1,patchCount=2),
    }
    lines=[]
    for marker,keys in FIELDS.items():
        record=' '.join(f'{k}={vals[marker].get(k,0)}' for k in keys)
        region=' region=mold' if marker==mold else ''
        lines.append(f'{marker} time_s={t}{region} {record}')
    lines.append(f'{PASS} time_s={t}')
    lines.append(f'{PATCH} time_s={t} region=mold patch=fluid_to_mold signedNativeHeatOut_W=-10')
    lines.append(f'{PATCH} time_s={t} region=mold patch=exterior signedNativeHeatOut_W=1')
    return '\n'.join(lines)


class CoupledLedger(unittest.TestCase):
    def test_two_steps_and_distinct_operator_boundary(self):
        r=audit(step()+'\n'+step(t=2,old=110),2)
        self.assertEqual(r['complete_accepted_steps'],2)
        self.assertAlmostEqual(r['sum_discrete_operator_balance_J'],0)
        self.assertAlmostEqual(r['sum_boundary_diagnostic_balance_J'],2)
        self.assertAlmostEqual(r['records'][1]['mold_history_difference_J'],0)
        self.assertAlmostEqual(r['records'][0]['volume_decomposition_difference_m3'],0)
        self.assertFalse(r['global_CHT_energy_verified'])
        self.assertFalse(r['physical_shrinkage_validated'])

    def test_missing_mold(self):
        with self.assertRaisesRegex(ValueError,'incomplete'):
            audit('\n'.join(l for l in step().splitlines() if 'MOLD_ENERGY' not in l),1)

    def test_duplicate_marker(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            audit(step()+'\n'+step(),1)

    def test_duplicate_patch(self):
        with self.assertRaisesRegex(ValueError,'duplicate mold patch'):
            audit(step()+'\n'+step().splitlines()[-1],1)

    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError,'nonfinite'):
            audit(step().replace('conversion_m3=-0.1','conversion_m3=nan'),1)

    def test_inconsistent_dt(self):
        with self.assertRaisesRegex(ValueError,'inconsistent coupled dt'):
            audit(step().replace('region=mold dt_s=1','region=mold dt_s=0.5'),1)

    def test_time_gap(self):
        with self.assertRaisesRegex(ValueError,'noncontiguous'):
            audit(step()+'\n'+step(t=3,old=110),3)

    def test_patch_coverage(self):
        log=step()+'\n'+'\n'.join(step(t=2,old=110).splitlines()[:-1])
        with self.assertRaisesRegex(ValueError,'patch count mismatch'):
            audit(log,2)

    def test_incomplete_first_patch_set(self):
        with self.assertRaisesRegex(ValueError,'patch count mismatch'):
            audit('\n'.join(step().splitlines()[:-1]),1)

    def test_wrong_region(self):
        with self.assertRaisesRegex(ValueError,'unexpected mold region'):
            audit(step().replace('region=mold','region=fluid'),1)

    def test_missing_final_step(self):
        with self.assertRaisesRegex(ValueError,'final native time'):
            audit(step(),2)

    def test_history_difference_visible(self):
        r=audit(step()+'\n'+step(t=2,old=111),2)
        self.assertEqual(r['records'][1]['mold_history_difference_J'],1)
        self.assertFalse(r['interface_pairing_verified'])

if __name__=='__main__':
    unittest.main()
