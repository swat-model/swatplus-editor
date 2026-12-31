from peewee import *
from .base import BaseModel

class Soils_sol(BaseModel):
	name = CharField(unique=True)
	hyd_grp = CharField()
	dp_tot = DoubleField()
	anion_excl = DoubleField()
	perc_crk = DoubleField()
	texture = CharField(null=True)
	description = TextField(null=True)


class Soils_sol_layer(BaseModel):
	soil = ForeignKeyField(Soils_sol, on_delete='CASCADE', related_name='layers')
	layer_num = IntegerField()
	dp = DoubleField()
	bd = DoubleField()
	awc = DoubleField()
	soil_k = DoubleField()
	carbon = DoubleField()
	clay = DoubleField()
	silt = DoubleField()
	sand = DoubleField()
	rock = DoubleField()
	alb = DoubleField()
	usle_k = DoubleField()
	ec = DoubleField()
	caco3 = DoubleField(null=True)
	ph = DoubleField(null=True)


class Nutrients_sol(BaseModel):
	name = CharField(unique=True)
	exp_co = DoubleField()
	lab_p = DoubleField()
	nitrate = DoubleField()
	fr_hum_act = DoubleField()
	hum_c_n = DoubleField()
	hum_c_p = DoubleField()
	inorgp = DoubleField()
	watersol_p = DoubleField()
	h3a_p = DoubleField()
	mehlich_p = DoubleField()
	bray_strong_p = DoubleField()
	description = TextField(null=True)

	@classmethod
	def create_default(cls):
		"""Create the initial nutrients record for a GIS import."""
		return cls.create(
			name='soilnut1',
			exp_co=0.0005,
			lab_p=5,
			nitrate=7,
			fr_hum_act=0.02,
			hum_c_n=10,
			hum_c_p=80,
			inorgp=3.5,
			watersol_p=0.15,
			h3a_p=0.25,
			mehlich_p=1.2,
			bray_strong_p=0.85
		)


class Soils_lte_sol(BaseModel):
	name = CharField(unique=True)
	awc = DoubleField()
	por = DoubleField()
	scon = DoubleField()
