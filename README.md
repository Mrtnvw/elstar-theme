# Elstar theme

<!-- ha-marketplace:exclude-start -->
[![Open the Elstar theme in the Marketplace of your Home Assistant](https://img.shields.io/badge/Marketplace-available-41BDF5)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Mrtnvw&repository=elstar-theme&category=theme) [![Latest version](https://img.shields.io/github/v/release/Mrtnvw/elstar-theme)](https://github.com/Mrtnvw/elstar-theme/releases/latest)
<!-- ha-marketplace:exclude-end -->

A calm, glass-style theme for Home Assistant, in light and dark.

**Looking for the whole dashboard? Start at [Elstar dashboard](https://github.com/Mrtnvw/elstar-dashboard).** That page explains everything, including this theme.

[![A desk with the Elstar dashboard on a monitor and on a phone, half in the evening and half by day](images/elstar.webp)](https://github.com/Mrtnvw/elstar-dashboard)

![Elstar Glass in light and dark on a standard dashboard](images/glass.webp)

You get two themes:

- **Elstar Glass** has see-through cards on a colourful background, and works with any dashboard.
- **Elstar** has solid cards. The [Elstar dashboard](https://github.com/Mrtnvw/elstar-dashboard) uses this one by itself.

<!-- ha-marketplace:exclude-start -->
## Install

Open the Marketplace in Home Assistant (called HACS in older versions), search for **Elstar** and pick **Elstar Theme**. Choose **Install**.

Can't find it? Your Marketplace may still have an older list. Then use [this link](https://my.home-assistant.io/redirect/hacs_repository/?owner=Mrtnvw&repository=elstar-theme&category=theme): Home Assistant asks whether to add the theme as a custom repository. Choose **Add**, and then **Install**. If it asks you to connect a GitHub account, do that once and open the link again.
<!-- ha-marketplace:exclude-end -->

## Use it

Click your name at the bottom left and pick the theme there.

Is it not in the list? Then `configuration.yaml` misses this line. Add it and restart:

```yaml
frontend:
  themes: !include_dir_merge_named themes
```

## Updates

Updates appear under **Settings > Updates** and load by themselves. Don't edit the theme file: an update replaces it. To change something, copy the theme to a file of your own under a new name.

The `th-*` variables are the meaning colours of the dashboard cards: orange for heat and attention, amber for light, blue for cold and power, green for fine, red for danger. All of them are explained in the [style guide](https://github.com/Mrtnvw/elstar-dashboard/blob/main/docs/style-guide.md).

## Notices

- Elstar is an independent community project. It is not made, endorsed or supported by Apple, Home Assistant or the Open Home Foundation.
- iPhone and Mac are trademarks of Apple Inc. Home Assistant is a trademark of its owner. The names are used only to say what this works with.
- This project contains no Apple fonts, icons, images or code. Text uses the font already on your device. Icons are referenced by name from Material Design Icons, which Home Assistant includes.
- The design was directed by a human and the code was written with the help of Claude, an AI model by Anthropic.

MIT licence, see [LICENSE](LICENSE).
