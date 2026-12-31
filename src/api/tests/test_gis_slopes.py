"""Run from src/api with python -m unittest discover -s tests."""

import unittest

from peewee import SqliteDatabase

from actions import import_gis, import_gis_legacy
from database.project import connect, gis, hru, hydrology, init, regions, routing_unit, soils


class GisSlopeTests(unittest.TestCase):
	# Soil group, percent slope, length (m), perco, cn3_swf, latq_co.
	cases = [
		('A', 0.5, 121, 0.9, 0.95, 0.01),
		('A', 13, 10, 0.9, 0, 0.9),
		('B', 6, 30, 0.5, 0.3, 0.2),
		('C', 5, 30, 0.5, 0.3, 0.2),
		('C', 12, 10, 0.05, 0, 0.9),
		('D', 2, 90, 0.05, 0.3, 0.2),
		('D', 4, 60, 0.05, 0.3, 0.2),
	]

	def test_current_import(self):
		self.check_import(import_gis.GisImport)

	def test_legacy_import(self):
		self.check_import(import_gis_legacy.GisImport)

	def check_import(self, importer):
		tables = [
			gis.Gis_subbasins, gis.Gis_lsus, gis.Gis_hrus, soils.Soils_sol,
			soils.Nutrients_sol, init.Soil_plant_ini, hydrology.Hydrology_hyd,
			hydrology.Topography_hyd, hydrology.Field_fld, routing_unit.Rout_unit_rtu,
			connect.Rout_unit_con, hru.Hru_data_hru, connect.Hru_con,
			connect.Rout_unit_ele, regions.Ls_unit_ele,
		]
		with SqliteDatabase(':memory:') as db, db.bind_ctx(tables, bind_refs=False, bind_backrefs=False):
			db.create_tables(tables)
			gis.Gis_subbasins.create(
				area=len(self.cases), slo1=1, len1=1, sll=1, lat=0, lon=0, elev=1, elevmin=0, elevmax=2)
			for i, (group, slope, *_) in enumerate(self.cases, 1):
				soil = soils.Soils_sol.create(name=f'soil{i}', hyd_grp=group, dp_tot=100, anion_excl=0, perc_crk=0)
				gis.Gis_lsus.create(
					id=i, category=1, channel=1, area=1, slope=slope, len1=1, csl=1, wid1=1, dep1=1, lat=0, lon=0, elev=1)
				gis.Gis_hrus.create(
					id=i, lsu=i, arsub=len(self.cases), arlsu=1, landuse='AGRL', arland=1,
					soil=soil.name, arso=1, slp='0-100', arslp=1, slope=slope, lat=0, lon=0, elev=1)

			# Exercise the real inserts without a project file or land use database.
			api = importer.__new__(importer)
			api.project_db = db
			api.gis_to_rtu_ids = {}
			api.insert_landuse = lambda: {'agrl': 1}
			api.insert_routing_units()
			api.insert_hrus()

			nutrients = soils.Nutrients_sol.get()
			self.assertEqual((nutrients.exp_co, nutrients.nitrate, nutrients.bray_strong_p), (0.0005, 7, 0.85))

			for i, (group, slope, length, perco, cn3_swf, latq_co) in enumerate(self.cases, 1):
				unit = hru.Hru_data_hru.get_by_id(i)
				hyd = unit.hydro
				with self.subTest(group=group, slope=slope, table='hydrology'):
					self.assertEqual(hyd.pet_co, 1.0)
					self.assertEqual((hyd.perco, hyd.cn3_swf, hyd.latq_co), (perco, cn3_swf, latq_co))
				for topo in (unit.topo, routing_unit.Rout_unit_rtu.get_by_id(i).topo):
					with self.subTest(group=group, slope=slope, table=topo.name):
						self.assertAlmostEqual(topo.slp, slope / 100)
						self.assertEqual((topo.slp_len, topo.lat_len), (length, length))
