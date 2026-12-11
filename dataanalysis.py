      ## DATA PLOTTING & ANALYSIS ##

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

mydata = pd.read_csv('data_elysa.csv')
#print(data.head())
#print(data.shape)

#get groups
aligned =  mydata[ mydata['trial'].isin([1, 5, 9, 13, 17])]
rotated = mydata[mydata['condition']=='rotated']
nocursor = mydata[mydata['condition']=='nocursor']
washout = mydata[ mydata['trial'].isin([4, 8, 12, 16, 20])]


# look at hand reach across rotation groups:
rot_group = rotated.groupby('rotation_angle')['reach_dev'].mean()
#print(rot_group)
r = stats.linregress(rot_group.index, rot_group.values)
print(r.rvalue, r.pvalue)
#we see a linear relationship (r = 0.85) between rotation angle and hand deviation. Though not significant (p = 0.067)


#do rotated reaches differ from aligned?
t_stat, p_val = stats.ttest_rel(
    aligned['reach_dev'],
    rotated['reach_dev']
)

print(f"T-statistic: {t_stat:.4f}, P-value: {p_val:.4f}")
# p = 0.013 so yes!


# look at nocursor reach across rotation groups:
baseNormalized = nocursor['reach_dev'].values - aligned['reach_dev'].values
x = stats.linregress(rot_group.index, baseNormalized)
print(x.rvalue, x.pvalue)
#we see a weak linear relationship (r = 0.19). This is expected as nocursor reaches (aftereffects) are saturated or capped at 15 degrees


#do nocursor differ from rotated?
t_stat, p_val = stats.ttest_rel(
    baseNormalized,
    rotated['reach_dev']
)

print(f"T-statistic: {t_stat:.4f}, P-value: {p_val:.4f}")
# p = 0.01 so yes!


                                            # plots

#  mean reach deviation across rotation groups:
plt.figure()
plt.scatter(rot_group.index, rot_group.values, color='hotpink')
plt.plot(rot_group.index,r.slope * rot_group.index + r.intercept, 'k-') #regression line
plt.xlabel('Rotation (degrees)')
plt.ylabel('Hand Deviation (degrees)')
plt.title('Hand Reach Deviation during Cursor Rotation')



# no cursor reaches
plt.figure()
plt.scatter(rotated['rotation_angle'], nocursor['reach_dev'], color='cadetblue')
plt.axhline(y=0, color='black', linestyle='--', linewidth=1) # 0 implies no aftereffects

plt.plot(rotated['rotation_angle'],x.slope * rotated['rotation_angle'] + x.intercept, 'k-')
plt.xlabel('Rotation (degrees)')
plt.ylabel('Hand Deviation (degrees)')
plt.title('No-cursor Reach Deviation compared to received Rotation')
plt.show()