# A one-change Wiener baseline

Index observations from 0 through $n$. For each positive elapsed time $h_i$, the indicator increment $d_i$ follows an independent Gaussian law within stage $j$.

$$d_i \sim N(\mu_j h_i,\sigma^2 h_i)$$

For an increment block $B$ the maximum likelihood drift and weighted residual are

$$\hat\mu_B = \frac{\sum_{i \in B} d_i}{\sum_{i \in B} h_i}, \qquad S_B = \sum_{i \in B} \frac{(d_i-\hat\mu_B h_i)^2}{h_i}.$$

A split at observation $k$ assigns increments 1 through $k$ to the first block and the rest to the second. Both stages share a diffusion estimate $\hat\sigma^2 = S/n$, where $S$ sums the block residuals. The weighted running variance of $d_i/h_i$ with weights $h_i$ gives all left and right costs in linear time and space.

After dropping constants shared between candidates, the score is

$$C=n\log(S/n)+p\log n.$$

Use $p=2$ for a single drift plus diffusion and $p=4$ for two drifts, diffusion and one searched split. This BIC-style penalty is a model-selection heuristic for a discrete change location. Select two stages only when the single-stage score exceeds the best two-stage score. A detected change may also be a decrease in drift. The algorithm does not label its physical cause.

## First passage

With positive final drift $\mu$, current distance $a>0$ to threshold and fixed diffusion $\sigma$, the remaining first-passage time has inverse Gaussian mean $a/\mu$ and shape $a^2/\sigma^2$. For $u>0$,

$$F(u)=\Phi\left(\frac{\mu u-a}{\sigma\sqrt u}\right)+\exp\left(\frac{2\mu a}{\sigma^2}\right)\Phi\left(-\frac{\mu u+a}{\sigma\sqrt u}\right).$$

The implementation evaluates the second term with a scaled complementary error function to avoid exponential overflow. Bisection gives the 5th, 50th and 95th percentiles. This interval describes future process noise under fixed estimates. It omits estimation and stage-selection uncertainty.

A missing observation lengthens an increment. The method cannot locate a change inside that gap or exclude an unseen threshold crossing between samples. It assumes the bearing is still operating at the prediction time. Historic threshold checks cover recorded values only. Zero-residual fits are rejected. Rescale inputs if the numerical range is extreme.

For background on Wiener first passage, see the [JSM risk analysis paper](https://ww2.amstat.org/meetings/proceedings/2014/data/assets/pdf/310854_86246.pdf). The project implements a simplified research baseline and makes no claim of replicating a specific paper.
